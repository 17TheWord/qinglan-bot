# 运行配置

配置通过 NoneBot 配置文件（`.env`）或环境变量提供。未填写时使用默认值。

## 基础配置

```dotenv
DRIVER=~fastapi+~httpx+~websockets
HOST=0.0.0.0
PORT=8080
SUPERUSERS=["123456789"]
```

- `DRIVER`：NoneBot 驱动。青岚Bot 支持 OneBot、QQ 官方和 Minecraft，推荐使用 `~fastapi+~httpx+~websockets`。
- `SUPERUSERS`：超级用户列表，可在任意聊天管理绑定，私聊仅超级用户可用。

## 数据库连接

```dotenv
SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
```

- 默认不指定时由 nonebot-plugin-orm 使用插件本地数据目录中的 SQLite。
- SQLite 会自动启用外键约束、WAL 与忙等待。
- PostgreSQL 需安装 `qinglan-bot[postgres]`，示例：`postgresql+psycopg://user:password@host:5432/qinglan`，也可使用 `postgresql+asyncpg://`。
- 部署前建议执行 `qinglan-bot db upgrade` 与 `qinglan-bot db check`。

## 消息格式

```dotenv
SAY_WAY=：
```

- 平台发言者名称与消息正文之间的间隔，默认中文冒号。

## 频道管理员身份组

```dotenv
GUILD_ADMIN_ROLES=["频道主", "超级管理员"]
```

- QQ 频道中允许执行绑定管理命令的身份组名称。

## 并发发送上限

```dotenv
MAX_CONCURRENT_DELIVERIES=10
```

- 单次事件并发发送目标数的上限，取值 1 到 50。

## 平台适配器配置

OneBot V11、QQ 官方与 Minecraft 的具体连接项见 [平台连接配置](../install/platforms.html)。
