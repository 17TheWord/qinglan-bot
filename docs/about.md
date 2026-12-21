# 关于

青岚Bot 是通过 NoneBot2 连接多个聊天平台与 Minecraft 服务器的消息互通机器人。0.2.0 是独立 Bot 方向的重写版本，聚焦 QQ 生态（OneBot V11、QQ 官方群、QQ 频道）与 Minecraft 的双向文本互通、动态绑定和管理命令。

## 更新记录

- 前往 [Releases](https://github.com/17TheWord/qinglan-bot/releases/) 查看。

## 环境

- Python：`3.12` 及以上（推荐 `3.14`）
- 框架：NoneBot2 2.5+
- 平台适配器：nonebot-adapter-onebot、nonebot-adapter-qq、nonebot-adapter-minecraft
- 数据库：SQLAlchemy + Alembic，通过 nonebot-plugin-orm 管理；默认 SQLite，可选 PostgreSQL
- 命令：Alconna（nonebot-plugin-alconna）

## 架构概览

- `core/`：领域模型、端口协议与 `BridgeService` 双向编排，不依赖具体 NoneBot 适配器。
- `persistence/`：ORM 模型与基于 SQLAlchemy 的路由仓储。
- `platforms/`：OneBot、QQ、Minecraft 消息解析、消息渲染与 Alconna 目标发送。
- `commands/`：`/mc` 管理命令与权限策略。
- `admin/`：绑定管理服务，后续 WebUI 可复用。
- `runtime/`：容器装配、有界并发投递、数据库保护与连接状态。
- `qinglan_cli/`：`db upgrade`、`db check`、`run` 运维命令。

## 0.2.0 说明

- 不兼容 0.1.x 的数据库与旧命令，不迁移旧数据。
- 当前未实现 RCON、Title、ActionBar、图片渲染与 WebUI。
- 旧版本代码按其原有许可证发布，0.2.0 起使用 MIT 许可证。

## 获取帮助

- [Issues](https://github.com/17TheWord/qinglan-bot/issues)
- [Pull requests](https://github.com/17TheWord/qinglan-bot/pulls)

## 贡献与支持

觉得好用可以给这个项目点一个 `Star`，也欢迎提交 Issue 或 Pull Request。
