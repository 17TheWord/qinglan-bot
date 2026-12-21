# 前提条件

::: warning 环境要求
青岚Bot 基于 [NoneBot2](https://github.com/nonebot/nonebot2) 开发，需要：

- Python **3.12 及以上**，推荐 **3.14**
- 能访问 PyPI 或使用本地构建产物安装依赖
:::

## 数据库

- 默认使用 SQLite，数据库文件位于 NoneBot 插件数据目录；推荐通过 `SQLALCHEMY_DATABASE_URL` 显式指定路径。
- 可选使用 PostgreSQL，需要安装 `qinglan-bot[postgres]` 额外依赖。
- 启动 Bot 前请先执行 `qinglan-bot db upgrade` 创建或升级数据库表结构。

## 选择安装方式

- 独立部署：见 [使用 uv 或 pip 安装](./pip.html)
- 已有 NoneBot2 项目：见 [作为 NoneBot2 插件安装](./nonebot.html)
- 容器部署：见 [Docker 部署](../docker.html)

安装完成后请继续阅读 [平台连接配置](../platforms.html)，将机器人连接到 QQ/OneBot 和 Minecraft 服务器。
