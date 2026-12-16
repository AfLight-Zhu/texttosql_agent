# 智慧问数 — Text-to-SQL 智能数据查询代理

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-REST-green)
![Vue](https://img.shields.io/badge/Vue-3-brightgreen)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

> 用自然语言提问，AI 自动理解、查询并可视化数据。

## 📋 项目简介

**智慧问数**是一个基于 LLM 的 Text-to-SQL 智能代理系统，用户只需输入自然语言问题，系统即可自动完成：**语义理解 → 知识检索 → SQL 生成 → 结果查询 → 图表展示** 的全链路流程。

系统采用 **LangGraph** 构建了结构化的 Agent 工作流，通过多轮推理与纠错机制实现高可靠性的 NL2SQL。

### 核心流程

```
用户提问 → 关键词抽取 → 多路知识召回(列/值/指标) → 
上下文融合 → 表与指标筛选 → 日期/数据库补充 → 
SQL 生成 → 语法校验 → (纠错循环) → SQL 执行 → 结果返回
```

## 🏗 项目架构

```text
texttosql_agent/
├── data-agent/              # Python 后端 (FastAPI + LangGraph)
│   ├── app/
│   │   ├── agent/           # LangGraph Agent 核心
│   │   │   ├── graph.py     # 状态图编排 (12 个节点)
│   │   │   ├── llm.py       # LLM 客户端初始化
│   │   │   ├── state.py     # Agent 状态定义
│   │   │   ├── context.py   # Agent 上下文定义
│   │   │   └── nodes/       # 各处理节点实现
│   │   │       ├── extract_keywords.py      # 关键词抽取
│   │   │       ├── recall_column.py         # 字段语义召回
│   │   │       ├── recall_value.py          # 值全文检索
│   │   │       ├── recall_metric.py         # 指标语义召回
│   │   │       ├── merge_retrieved_info.py  # 多路召回融合
│   │   │       ├── filter_table.py          # 表筛选
│   │   │       ├── filter_metric.py         # 指标筛选
│   │   │       ├── add_extra_context.py     # 上下文补充
│   │   │       ├── generate_sql.py          # SQL 生成
│   │   │       ├── validate_sql.py          # SQL 校验
│   │   │       ├── correct_sql.py           # SQL 纠错
│   │   │       └── execute_sql.py           # SQL 执行
│   │   ├── api/             # FastAPI 路由层
│   │   │   ├── routers/
│   │   │   │   ├── query_router.py     # 查询 API (SSE 流式)
│   │   │   │   ├── upload_router.py    # 文件上传 API
│   │   │   │   ├── chart_router.py     # 图表推断 API
│   │   │   │   └── export_router.py    # 数据导出 API
│   │   │   └── schemas/      # Pydantic 请求/响应模型
│   │   ├── services/         # 业务服务层
│   │   │   ├── query_service.py       # 查询编排
│   │   │   ├── upload_service.py      # 文件上传与建表
│   │   │   ├── chart_service.py       # 图表类型自动推断
│   │   │   ├── export_service.py      # 数据导出
│   │   │   ├── meta_knowledge_service.py # 元知识库构建
│   │   │   └── file_parser.py         # 文件解析
│   │   ├── clients/          # 外部客户端管理
│   │   │   ├── mysql_client_manager.py
│   │   │   ├── qdrant_client_manager.py
│   │   │   ├── es_client_manager.py
│   │   │   └── embedding_client_manager.py
│   │   ├── repositories/     # 数据访问层
│   │   │   ├── mysql/meta/   # 元数据仓储
│   │   │   ├── mysql/dw/     # 数仓储
│   │   │   ├── qdrant/       # 向量检索仓储
│   │   │   └── es/           # 全文检索仓储
│   │   ├── entities/         # 领域实体
│   │   ├── models/           # SQLAlchemy ORM 模型
│   │   ├── prompt/           # Prompt 模板管理
│   │   └── conf/             # 应用配置
│   ├── prompts/              # LLM Prompt 模板
│   ├── conf/                 # YAML 配置文件
│   ├── main.py               # FastAPI 入口
│   └── pyproject.toml        # Python 项目元数据
│
├── data-agent-fronted/       # Vue 3 前端
│   ├── src/
│   │   ├── App.vue           # 主界面 (对话UI)
│   │   ├── api/              # API 调用层
│   │   ├── components/       # Vue 组件
│   │   │   ├── FileUpload.vue    # 文件上传组件
│   │   │   ├── QueryResult.vue   # 查询结果表格
│   │   │   ├── ResultChart.vue   # ECharts 图表
│   │   │   └── HelloWorld.vue
│   │   └── composables/      # 组合式逻辑
│   │       ├── useChat.js    # 对话逻辑 (SSE 流式)
│   │       ├── useChart.js   # 图表生成
│   │       ├── useUpload.js  # 上传逻辑
│   │       └── useExport.js  # 导出逻辑
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── docker/                   # Docker 基础设施
│   ├── docker-compose.yaml   # 服务编排
│   ├── mysql/                # 数据库初始化脚本
│   │   ├── meta.sql          # 元数据库表结构
│   │   └── dw.sql            # 数仓表结构与样例数据
│   ├── elasticsearch/        # ES (含 IK 分词插件)
│   └── embedding/            # BGE 中文 Embedding 模型
│
├── archive/                  # 测试数据 (Excel/CSV)
└── prompts/                  # 共享 Prompt 模板
```

## 🧠 核心架构详解

### Agent 工作流 (LangGraph)

系统使用 **LangGraph StateGraph** 构建有向无环图，共包含 12 个处理节点：

```text
[START]
   │
   ▼
┌─────────────────────────────────────────────┐
│  extract_keywords    (jieba 关键词抽取)      │
└────┬──────────────┬──────────────┬──────────┘
     │              │              │
     ▼              ▼              ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│recall_   │ │recall_   │ │recall_   │
│column    │ │value     │ │metric    │
│(Qdrant)  │ │(ES)      │ │(Qdrant)  │
└─────┬────┘ └─────┬────┘ └─────┬────┘
      │            │            │
      └────────────┼────────────┘
                   ▼
┌──────────────────────────────────────┐
│  merge_retrieved_info   (信息融合)    │
└──────────┬───────────────┬───────────┘
           │               │
           ▼               ▼
┌──────────────┐  ┌──────────────────┐
│ filter_table │  │  filter_metric   │
│ (表筛选)     │  │  (指标筛选)      │
└──────┬───────┘  └───────┬──────────┘
       │                  │
       └───────┬──────────┘
               ▼
┌──────────────────────────────┐
│  add_extra_context           │
│  (补充日期/数据库上下文)      │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐
│  generate_sql   (LLM 生成)   │
└──────────────┬───────────────┘
               ▼
┌──────────────────────────────┐
│  validate_sql  (语法校验)     │
└──────┬──────────────┬────────┘
       │              │
     通过            不通过
       │              │
       │              ▼
       │  ┌──────────────────────┐
       │  │  correct_sql (纠错)  │
       │  └──────────┬───────────┘
       │             │
       ▼             ▼
┌──────────────────────────────┐
│  execute_sql   (SQL 执行)     │
└──────────────┬───────────────┘
               ▼
             [END]
```

### 多路知识召回

系统通过三种不同的检索策略，全面理解用户意图：

| 召回方式 | 存储引擎 | 检索方式 | 作用 |
|---------|---------|---------|------|
| **字段召回** | Qdrant | 语义向量检索 | 找到与查询语义相关的数据列 |
| **值召回** | Elasticsearch | 全文检索 | 匹配查询中的具体数据值 |
| **指标召回** | Qdrant | 语义向量检索 | 匹配业务指标定义 |

### 技术支持

- **中文 NLP**: jieba 分词 + BGE 中文 Embedding 模型
- **语义搜索**: Qdrant 向量数据库 (COSINE 距离)
- **全文搜索**: Elasticsearch + IK 中文分词插件
- **LLM 推理**: 兼容 OpenAI 协议的 LLM API
- **流式响应**: Server-Sent Events (SSE) 实时推送处理进度

## 🔧 环境要求

- Python >= 3.12
- Node.js >= 18
- Docker & Docker Compose
- MySQL 8.0 (或使用 Docker)
- 至少 8GB 可用内存 (embedding 服务约需 4GB)

## 🚀 快速启动

### 1. 启动基础设施

```bash
cd docker
docker compose up -d mysql elasticsearch kibana qdrant embedding
```

### 2. 初始化元知识库

```bash
cd data-agent
# 安装依赖
uv sync
# 激活虚拟环境后，构建知识库
uv run python -m app.scripts.build_meta_knowledge -c conf/meta_config.yaml
```

### 3. 启动后端

```bash
cd data-agent
uv run python main.py
# FastAPI 服务启动在 http://localhost:8081
```

### 4. 启动前端

```bash
cd data-agent-fronted
npm install
npm run dev
# 前端开发服务启动在 http://localhost:5173
```

### 5. 访问应用

打开浏览器访问 `http://localhost:5173`

### 6. (可选) 上传数据

支持上传 **CSV** / **XLSX** / **XLS** 文件，系统会自动解析并在 MySQL 中建表、注册到知识库。

## ⚙️ 配置说明

主要配置集中在 [data-agent/conf/app_config.yaml](data-agent/conf/app_config.yaml)：

| 配置项 | 说明 |
|-------|------|
| `db_meta` | 元数据库 (MySQL) 连接信息 |
| `db_dw` | 数据仓库 (MySQL) 连接信息 |
| `qdrant` | 向量数据库连接与向量维度 |
| `embedding` | BGE Embedding 服务地址与模型 |
| `es` | Elasticsearch 连接与索引名 |
| `llm` | LLM 模型名、API Key 与 Base URL |
| `upload` | 文件上传限制 (大小/行数/格式) |

## 🧪 示例查询

上传样例数据或在已有数仓基础上，可以尝试以下问题：

- "统计去年各地区的销售总额"
- "查询各月订单数量趋势"
- "哪个产品销量最高？"
- "各品牌销售额排名"
- "本月销售额环比增长多少？"

## 📚 技术栈

| 层级 | 技术 | 用途 |
|-----|------|------|
| **后端框架** | FastAPI + Uvicorn | REST API + SSE 流式响应 |
| **Agent 编排** | LangGraph | 有向图状态机工作流 |
| **LLM 集成** | LangChain | Prompt 模板、链式调用 |
| **向量检索** | Qdrant | 语义相似度搜索 |
| **全文检索** | Elasticsearch + IK | 分词搜索数据值 |
| **嵌入模型** | BAAI/bge-large-zh-v1.5 | 中文文本向量化 |
| **关系数据库** | MySQL 8.0 | 元数据与数仓存储 |
| **前端框架** | Vue 3 + Vite | 单页应用 |
| **可视化** | ECharts | 数据图表展示 |
| **容器化** | Docker Compose | 服务编排部署 |

## 📄 数据库表结构

### 数仓 (dw) — 样例数据

- `fact_order` — 订单事实表 (含地区/产品/客户维度外键)
- `dim_region` — 地区维度 (省/区域/国家)
- `dim_customer` — 客户维度 (姓名/性别/会员等级)
- `dim_product` — 产品维度 (名称/品类/品牌)
- `dim_date` — 日期维度

### 元数据 (meta) — 知识库

- `table_info` — 表元信息
- `column_info` — 列元信息 (含别名、示例值)
- `metric_info` — 指标定义 (含口径/计算逻辑)
- `column_metric` — 列与指标的关联
- `upload_file` — 上传文件记录

## ✅ 测试

仓库提供无需 Docker、MySQL、Qdrant、Elasticsearch 或 API Key 的离线检查。在仓库根目录执行：

```bash
# 语法编译检查（只编译，不导入外部依赖）
python -m compileall -q data-agent/app

# 纯标准库单元测试：文档完整性、配置模板安全性、Prompt 纯函数、图节点定义
python -m unittest discover -s data-agent/tests -v
```

这两条命令也是 `ci/github-actions/ci.yml` 中定义的检查项（按文件内说明启用后，会在 push / PR 时自动执行）。
端到端功能验证需要按「快速启动」拉起完整环境，参见 [演示材料说明](docs/demo/README.md)。

## 🎬 演示材料

[docs/demo/README.md](docs/demo/README.md) 给出了 5 条真实样例问题、启动步骤摘要、
`curl` 调用 `/api/query` 的示例，以及**待补真实运行截图**的清单。
当前仓库不包含演示截图，请在真实环境跑通后再补充，不要使用生成图代替。

## 🙏 致谢

本项目站在以下开源项目与模型的肩膀上：LangGraph、LangChain、FastAPI、Qdrant、
Elasticsearch、BGE、Vue 3、ECharts、jieba 等。各项目的官网、仓库地址与许可证
见 [ATTRIBUTIONS.md](ATTRIBUTIONS.md)。

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源。
