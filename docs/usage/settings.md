# 运行配置

配置通过 NoneBot 配置文件或环境变量提供。未填写时使用默认值。

## 数据库连接

```dotenv
SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
```

- 默认不指定时由 nonebot-plugin-orm 使用插件本地数据目录中的 SQLite。
- SQLite 会自动启用外键约束、WAL 与忙等待。
- PostgreSQL 需安装 `qinglan-bot[postgres]`，示例：
  `postgresql+psycopg://user:password@host:5432/qinglan`。

## 消息格式

```dotenv
say_way=：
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

## 超级用户

```dotenv
SUPERUSERS=["123456789"]
```

- NoneBot SUPERUSER 可在任意平台聊天管理绑定，也可私聊使用管理命令。
