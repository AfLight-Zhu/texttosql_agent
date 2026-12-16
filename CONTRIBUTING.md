# 贡献指南

欢迎通过 Issue 与 Pull Request 改进本项目。为了让评审高效、可复现，请遵循以下约定。

## 开发环境

- Python >= 3.12（后端使用 PEP 695 类型参数语法），Node.js >= 18。
- 后端依赖：`cd data-agent && uv sync`；前端依赖：`cd data-agent-fronted && npm install`。
- 端到端运行需要 Docker Compose 拉起 MySQL / Elasticsearch / Qdrant / Embedding，
  并配置可用的 LLM。详见根目录 [README.md](README.md)。

## 提交前必做的检查

```bash
# 仓库根目录执行，无需任何外部服务
python -m compileall -q data-agent/app
python -m unittest discover -s data-agent/tests -v
```

CI 会对 `main` 分支的 push 与 PR 执行同样的两条命令。新增纯逻辑代码时，
请优先在 `data-agent/tests/` 中补充标准库测试，避免引入需要外部服务的单测依赖。

## 变更规范

1. 一个 PR 聚焦一件事；描述清楚"为什么改"与"如何验证"。
2. 保持文档与代码同步：新增/调整节点或配置项时，同步更新
   `docs/ARCHITECTURE.md` 与 README 对应章节。
3. 演示材料中不要写入真实 API Key、数据库密码或私有业务数据；截图见
   `docs/demo/README.md` 的真实截图清单。
4. 提交信息使用祈使句并标注范围，例如 `docs: 补充架构决策说明`、
   `test: 增加配置模板密钥检查`。
5. 引入第三方库或参考外部实现时，在 [ATTRIBUTIONS.md](ATTRIBUTIONS.md)
   补充名称、官网/仓库 URL 与许可证；新增文件采用 MIT 许可。

## 安全问题

**不要**在 Issue、PR 或提交中粘贴真实密钥。疑似安全问题请按
[SECURITY.md](SECURITY.md) 的私有渠道报告。
