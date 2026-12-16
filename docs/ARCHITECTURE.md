# 架构设计说明

本文描述 `texttosql_agent` 的真实实现结构，对应源码位于 `data-agent/app/agent/graph.py`、
`data-agent/app/agent/nodes/`、`data-agent/app/api/` 与 `data-agent/app/clients/`。

## 1. 系统架构

```mermaid
flowchart LR
    subgraph FE["前端层 · Vue 3 + Vite (data-agent-fronted)"]
        UI["对话界面 App.vue"]
        SSECLIENT["useChat.js · SSE 客户端"]
        CHART["ResultChart.vue · ECharts"]
        UI --> SSECLIENT
        UI --> CHART
    end

    subgraph BE["服务层 · FastAPI / Uvicorn :8081 (data-agent)"]
        ROUTER["POST /api/query 等路由"]
        SERVICE["QueryService / UploadService / ChartService / ExportService"]
        AGENT["LangGraph Agent · 12 节点状态图"]
        ROUTER --> SERVICE
        SERVICE --> AGENT
    end

    subgraph STORE["数据与检索层"]
        MYSQL[("MySQL 8.0<br/>meta 元数据 / dw 数仓")]
        QDRANT[("Qdrant<br/>列与指标向量")]
        ES[("Elasticsearch + IK<br/>取值全文检索")]
        EMB["BGE Embedding 服务 :8082"]
    end

    LLM["兼容 OpenAI 协议的 LLM API"]

    SSECLIENT -- "HTTP / text-event-stream" --> ROUTER
    AGENT -- "语义召回" --> QDRANT
    AGENT -- "全文召回 / EXPLAIN 校验 / 执行" --> ES
    AGENT -- "元数据与 SQL" --> MYSQL
    AGENT -- "文本向量化" --> EMB
    AGENT -- "Prompt 推理" --> LLM
```

要点：

- 前端只与 FastAPI 交互；查询响应为 `text/event-stream`，`stream_writer` 持续推送各步骤进度。
- `DataAgentContext` 在运行时注入 embedding 客户端与各仓储实例，图节点只依赖上下文接口，
  不直接创建数据库连接，便于替换实现与隔离测试。
- MySQL 承担两类职责：`meta` 库存元数据/指标定义，`dw` 存业务事实与维度表并负责 SQL 校验与执行。

## 2. Agent 12 节点状态图

```mermaid
flowchart TD
    START([START]) --> EK["extract_keywords<br/>jieba + LLM 关键词扩展"]
    EK --> RC["recall_column<br/>Qdrant 向量召回"]
    EK --> RV["recall_value<br/>ES 全文召回"]
    EK --> RM["recall_metric<br/>Qdrant 指标召回"]
    RC --> MG["merge_retrieved_info<br/>多路结果融合"]
    RV --> MG
    RM --> MG
    MG --> FT["filter_table<br/>表筛选"]
    MG --> FM["filter_metric<br/>指标筛选"]
    FT --> AC["add_extra_context<br/>补充日期与数据库方言"]
    FM --> AC
    AC --> GS["generate_sql<br/>LLM 生成"]
    GS --> VS["validate_sql<br/>MySQL EXPLAIN 校验"]
    VS -->|"error 为空"| EX["execute_sql<br/>执行并返回结果"]
    VS -->|"error 非空"| CS["correct_sql<br/>带报错信息重写"]
    CS --> EX
    EX --> FINISH([END])
```

状态载体是 `DataAgentState`（`TypedDict`）：`query`、`keywords`、三路 `retrieved_*`、
`table_infos`、`metric_infos`、`date_info`、`db_info`、`sql` 与 `error` 在节点间顺序传递。
`validate_sql` 通过条件边决定走向：`error is None` 进入 `execute_sql`，否则进入 `correct_sql`。

> 说明：当前实现中 `correct_sql` 之后直接进入 `execute_sql`，属于**单次纠错分支**，
> 并不回边到 `validate_sql` 再次校验。若未来需要多轮纠错，可在 `correct_sql` 与
> `validate_sql` 之间增加回流边并设置最大重试次数。

## 3. 设计决策

### 3.1 为什么要多路召回

业务问题里的信息形态并不相同：表字段名与指标定义表达的是**业务语义**，用户往往用口语化别名提问
（例如"销售额"对应 `order_amount`），适合用 BGE 向量在 Qdrant 中做近似语义检索；而具体取值
（例如品牌名、地区名）是**精确词面**，更适合 Elasticsearch 配合 IK 中文分词做全文匹配。
项目用 `extract_keywords` 先做 jieba 抽取再由 LLM 扩展关键词，随后并行三路召回，最后在
`merge_retrieved_info` 统一融合。这样既覆盖"说得不一样"的语义别名，也覆盖"写得一模一样"的字面值，
避免单一检索路径造成漏召回；并行 fan-out/fan-in 也控制了整体延迟。

### 3.2 为什么要 SQL 校验与纠错

LLM 生成的 SQL 常见问题包括臆造表名/字段、忽略指标口径、方言不匹配或语法错误。直接执行这类 SQL
会把失败暴露给终端用户，甚至带来误操作风险。因此 `validate_sql` 使用 MySQL 的
`explain {sql}`（`dw_mysql_repository.validate_sql`）做**不返回业务数据**的执行计划校验；
失败时把异常信息写入 `error`，由 `correct_sql` 连同原始查询、表信息、指标信息、日期与数据库环境
一起重新交给 LLM 生成修正版。同时 `generate_sql.prompt` 明确约束：只使用提供过的表和字段、
遵循指标口径、只读、单条语句、纯 SQL 文本输出。校验与纠错组合把"模型自由发挥"收敛到
可控的结构化流程中，是 NL2SQL 可靠性的关键一环。

### 3.3 其他取舍

- **状态驱动而非自由对话**：用 LangGraph 显式编排 12 个节点，每一步都有明确输入/输出，
  便于在 SSE 中展示进度、定位失败步骤与回放状态。
- **配置与代码分离**：`app_config.yaml` 描述 MySQL/Qdrant/ES/Embedding/LLM/上传限制，
  `meta_config.yaml` 描述要同步的表与指标；仓储层封装具体客户端细节。
- **离线可验证**：核心编排与配置不依赖外部服务即可做静态检查；`data-agent/tests/` 中的测试
  只使用标准库，能在 CI 中无 Docker、无数据库、无 API Key 运行。
