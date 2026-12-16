# 致谢与第三方声明

本项目自身代码采用 [MIT License](LICENSE)。实现与文档参考/使用了以下开源项目与模型，
其版权与许可证归各自所有者所有；具体条款请以官方仓库或模型卡的最新内容为准。

## 核心依赖

| 名称 | 用途 | 官网 / 仓库 | 许可证 |
| --- | --- | --- | --- |
| LangGraph | Agent 状态图编排 | https://github.com/langchain-ai/langgraph | MIT |
| LangChain | Prompt 模板与链式调用 | https://github.com/langchain-ai/langchain | MIT |
| FastAPI | REST API 与 SSE 流式响应 | https://github.com/fastapi/fastapi | MIT |
| Qdrant | 列与指标的向量检索 | https://github.com/qdrant/qdrant | Apache-2.0 |
| Elasticsearch | 取值全文检索 | https://github.com/elastic/elasticsearch | Elastic License 2.0（部分组件 Apache-2.0） |
| Elasticsearch Python Client | ES 异步客户端 | https://github.com/elastic/elasticsearch-py | Apache-2.0 |
| BAAI/bge-large-zh-v1.5 | 中文文本向量化模型 | https://huggingface.co/BAAI/bge-large-zh-v1.5 | MIT（以模型卡为准） |
| FlagEmbedding | BGE 系列训练/推理工具 | https://github.com/FlagOpen/FlagEmbedding | MIT |
| Vue 3 | 前端框架 | https://github.com/vuejs/core | MIT |
| ECharts | 查询结果可视化 | https://github.com/apache/echarts | Apache-2.0 |
| Docker Engine | 容器运行时 | https://github.com/moby/moby | Apache-2.0 |
| Docker Compose | 本地服务编排 | https://github.com/docker/compose | Apache-2.0 |

## 其他直接依赖

| 名称 | 用途 | 官网 / 仓库 | 许可证 |
| --- | --- | --- | --- |
| jieba | 中文关键词抽取 | https://github.com/fxsjy/jieba | MIT |
| MySQL Server | 元数据与数仓存储 | https://github.com/mysql/mysql-server | GPL-2.0（社区版服务端） |
| Kibana | ES 可视化与调试 | https://github.com/elastic/kibana | Elastic License 2.0 |
| Uvicorn | ASGI 服务器 | https://github.com/encode/uvicorn | BSD-3-Clause |
| Pydantic | 请求/响应模型校验 | https://github.com/pydantic/pydantic | MIT |
| SQLAlchemy | ORM 与 SQL 执行 | https://github.com/sqlalchemy/sqlalchemy | MIT |
| Vite | 前端构建工具 | https://github.com/vitejs/vite | MIT |
| Node.js | 前端运行时 | https://github.com/nodejs/node | MIT |
| pandas | 文件解析与数据处理 | https://github.com/pandas-dev/pandas | BSD-3-Clause |
| openpyxl | XLSX 文件读写 | https://openpyxl.readthedocs.io/ | MIT |
| OmegaConf | YAML 配置合并 | https://github.com/omg-org/omegaconf | BSD-3-Clause |
| Loguru | 日志输出 | https://github.com/Delgan/loguru | MIT |
| PyYAML | Prompt 上下文序列化 | https://github.com/yaml/pyyaml | MIT |
| Hugging Face Hub | 模型下载与缓存 | https://github.com/huggingface/huggingface_hub | Apache-2.0 |

如发现某项的许可证信息与官方声明不一致，请以对应项目的官方仓库或模型卡为准，并欢迎提交 PR 更正本文件。
