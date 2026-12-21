# 安装指南

青岚Bot 是一个 NoneBot2 应用，可以通过以下方式运行：

| 方式 | 适合场景 | 文档 |
| --- | --- | --- |
| pip / uv 独立运行 | 单独部署青岚Bot，使用内置 CLI 运维 | [独立安装](./qinglanbot/pip.html) |
| Docker / Compose | 容器部署，推荐生产使用 | [Docker 部署](./docker.html) |
| 作为 NoneBot2 插件 | 已有一个 NoneBot2 项目 | [插件安装](./qinglanbot/nonebot.html) |

## 平台连接

青岚Bot 通过 NoneBot2 适配器连接平台：

- OneBot V11：群聊消息收发，可参考 [OneBot V11 示例](./go-cqhttp.html)
- QQ 官方：QQ 群与 QQ 频道
- Minecraft：反向 WebSocket 或正向 WebSocket 连接 Minecraft 服务端

具体配置见 [平台连接配置](./platforms.html)。

## 版本说明

::: tip 0.2.0 不兼容 0.1.x
0.2.0 重写了数据库结构与命令体系，不迁移 0.1.x 的旧数据，也不兼容旧命令。检测到旧版 `tb_target_map` 数据库时会拒绝启动并提示先备份移走。
:::
