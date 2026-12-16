# 演示材料说明

本目录记录如何现场演示"智慧问数"的端到端能力。**当前仓库不含任何运行截图**，
下文列出的截图文件名仅是待补清单，待真实环境跑通后再填充。

## 1. 真实样例问题

以下问题来自项目 README「示例查询」一节，可在导入 `archive/` 样例数据或基于已有数仓后尝试：

1. 统计去年各地区的销售总额
2. 查询各月订单数量趋势
3. 哪个产品销量最高？
4. 各品牌销售额排名
5. 本月销售额环比增长多少？

## 2. 启动步骤摘要

完整步骤见根目录 [README.md](../../README.md)，这里只列演示前的检查项：

```bash
# 1) 基础设施：MySQL / Elasticsearch(+IK) / Kibana / Qdrant / Embedding
cd docker && docker compose up -d mysql elasticsearch kibana qdrant embedding

# 2) 后端依赖与元知识库
cd ../data-agent
uv sync
uv run python -m app.scripts.build_meta_knowledge -c conf/meta_config.yaml

# 3) 启动后端（:8081）与前端（:5173），分别在两个终端执行
uv run python main.py
cd ../data-agent-fronted && npm install && npm run dev
```

浏览器打开 `http://localhost:5173`。首次运行需等待 embedding 服务与知识库构建完成。

## 3. 接口调用示例（需先启动后端）

查询接口为 `POST /api/query`，请求体只有一个 `query` 字段，返回 `text/event-stream`，
可用 `-N` 关闭 curl 缓冲以观察逐步进度：

```bash
curl -N -X POST http://localhost:8081/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "统计去年各地区的销售总额"}'
```

> 该命令需要后端已启动，且 MySQL / Qdrant / Elasticsearch / Embedding 与 LLM 配置可用。
> 未启动后端时调用会得到连接失败，这不属于演示问题。

## 4. 截图待补清单

> **截图待补真实运行截图**。以下文件目前均不存在，请勿用示意图或生成图替代。

| 文件名（建议存放于 `docs/demo/screenshots/`） | 应截取的内容 |
| --- | --- |
| `01-home-chat.png` | 前端首页整体界面，含自然语言输入框与示例问题 |
| `02-streaming-progress.png` | 提问后 SSE 推送的各步骤进度（抽取关键字→召回→生成→校验） |
| `03-query-result.png` | 查询完成后返回的结构化结果表格 |
| `04-chart.png` | 自动推断生成的 ECharts 图表（如趋势/柱状图） |
| `05-upload.png` | 上传 CSV/XLSX 文件的入口与上传成功提示 |
| `06-api-sse.png` | 终端中 `curl -N` 输出的事件流片段 |

截图时请遮盖任何真实的 API Key、数据库连接信息或私有业务数据。
