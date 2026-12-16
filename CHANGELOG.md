# 变更日志

本文件按 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 的结构组织。
本项目不虚构版本号或发布日期，仅记录真实提交；完整历史以 `git log` 为准。

## [Unreleased]

### Added

- 离线单元测试：文档章节、配置模板密钥、Prompt 纯函数、图节点定义检查。
- 无外部依赖的 CI 工作流（语法编译 + 离线单元测试）。
- 架构设计文档：系统架构图与 12 节点状态图（Mermaid）及设计决策说明。
- 演示说明文档：样例问题、启动摘要、`curl` 示例与真实截图待补清单。
- MIT `LICENSE`、`CONTRIBUTING.md`、`SECURITY.md`、`ATTRIBUTIONS.md`。
- README 静态徽章、测试/演示/致谢章节与 MIT 许可链接。
- 安全配置模板 `data-agent/conf/app_config.example.yaml`（仅含占位值）。

### Changed

- README 顶部增加不依赖 star/build 数字的 shields.io 静态徽章。

## 基线提交（仓库已有历史）

- `c7f8763` Initial commit: texttosql_agent project — 后端、前端与配置初始代码。
- `ace798f` Add README.md — 项目说明与快速启动文档。
