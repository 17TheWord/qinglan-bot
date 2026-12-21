# 配置 OneBot V11 连接（go-cqhttp 示例）

青岚Bot 通过 OneBot V11 适配器连接 QQ 账号，可使用 [go-cqhttp](https://github.com/Mrs4s/go-cqhttp/releases/latest) 等 OneBot V11 实现。

::: danger 注意
青岚Bot 不包含 QQ 账号登录实现，需要自行运行 go-cqhttp 或其他 OneBot V11 实现。
:::

1. 下载并运行 go-cqhttp，选择反向 WebSocket 通信生成 `config.yml`。

2. 修改 `config.yml`，将反向 WebSocket 地址指向 NoneBot 驱动监听地址，例如：

```yml
servers:
  - ws-reverse:
      universal: ws://127.0.0.1:8080/onebot/v11/ws
```

3. 在青岚Bot 所在环境的 `.env` 中启用 OneBot 适配器连接，然后启动 go-cqhttp 与青岚Bot。

4. 在群聊中发送 `/mc help` 查看管理命令。
