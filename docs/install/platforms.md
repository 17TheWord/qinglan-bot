# 平台连接配置

::: tip 驱动要求
青岚Bot 同时支持 OneBot V11、QQ 官方与 Minecraft。推荐在 `.env` 中启用完整驱动：

```dotenv
DRIVER=~fastapi+~httpx+~websockets
```

QQ 官方适配器需要 HTTP 客户端能力，Minecraft/OneBot 适配器通常需要 WebSocket 能力。
:::

## OneBot V11

青岚Bot 接收 OneBot V11 群消息，并通过 OneBot API 发送消息。

推荐由 OneBot 实现（如 go-cqhttp）主动连接 NoneBot 的反向 WebSocket 服务：

```yaml
# go-cqhttp config.yml 示例
servers:
  - ws-reverse:
      universal: ws://127.0.0.1:8080/onebot/v11/ws
      access-token: ""
```

如果 OneBot 实现开启了访问令牌，在 NoneBot 配置中设置对应令牌，例如：

```dotenv
ONEBOT_V11_ACCESS_TOKEN=你的令牌
```

也可以使用正向 WebSocket：

```dotenv
ONEBOT_V11_WS_URLS=["ws://127.0.0.1:3001"]
```

更多 OneBot V11 配置见 [go-cqhttp 示例](./go-cqhttp.html) 与 `nonebot-adapter-onebot` 文档。

## QQ 官方

QQ 官方适配器通过 `nb` 的 `qq_bots` 配置项（环境变量 `QQ_BOTS`）配置机器人账号，支持 QQ 官方群与 QQ 频道。请在 NoneBot 的 `.env` 中按照 `nonebot-adapter-qq` 文档配置：

```dotenv
QQ_BOTS=[{"id":"你的机器人ID","secret":"你的机器人密钥"}]
```

- 群消息使用 `group_openid` 作为聊天目标 ID。
- 频道消息使用 `channel_id` 作为聊天目标 ID。
- 频道的管理员身份组默认包含 `频道主`、`超级管理员`，可通过 `GUILD_ADMIN_ROLES` 调整。

具体字段以当前 `nonebot-adapter-qq` 版本为准。

## Minecraft

青岚Bot 通过 Minecraft 适配器接收服务器事件并发送消息。推荐 Minecraft 端连接 NoneBot 的反向 WebSocket 服务：

```text
ws://127.0.0.1:8080/minecraft/ws
```

连接时需携带：

- `x-self-name`：服务器名称（URL 编码），例如 `Server1`；该名称也会作为 Minecraft Bot 的 `self_id`，用于 `/mc bind`。
- `Authorization: Bearer <MINECRAFT_ACCESS_TOKEN>`：当配置了访问令牌时需要。

在 `.env` 中配置：

```dotenv
MINECRAFT_ACCESS_TOKEN=设置一个访问令牌
```

也支持让 NoneBot 主动连接 Minecraft 端：

```dotenv
MINECRAFT_WS_URLS={"Server1": ["ws://127.0.0.1:3001/minecraft/ws"]}
```

Minecraft 服务器连接成功后，在目标 QQ/OneBot 群聊或 QQ 频道中执行：

```text
/mc bind Server1
```
