# 青岚Bot

基于 [NoneBot2](https://github.com/nonebot/nonebot2) 的 Minecraft 服务器与 QQ 生态消息互通机器人。

文档站点：<https://17theword.github.io/qinglan-bot/>

> **0.2.0 为不兼容重写版本**：不迁移 0.1.x 的数据库与命令。启动时检测到旧版 `tb_target_map` 数据库会明确拒绝并提示先备份移走，不会自动改写。

## 功能

- 支持 **OneBot V11 群聊**、**QQ 官方群**、**QQ 频道** 与 **Minecraft** 双向文本互通。
- Minecraft 聊天与加入、离开、死亡、成就通知同步到已绑定的平台目标。
- 动态绑定保存在数据库，重启后自动恢复；无需在静态配置中维护群与服务器映射。
- 群聊内管理命令：绑定、解绑、查看列表、连接状态与帮助。
- Minecraft 消息渲染支持回复摘要、图片/视频链接等可读降级。
- 多目标投递受控并发，单个服务器或平台目标失败不影响其他目标。
- 默认 SQLite，可选 PostgreSQL；数据库迁移使用官方 nonebot-plugin-orm（SQLAlchemy/Alembic）。

## 环境要求

- Python **3.12 及以上**，推荐 **3.14**。
- 依赖由 `uv.lock` 锁定。

## 安装与启动

### 使用 uv 直接运行

```bash
uv sync --all-extras
```

在项目目录创建 `.env`（至少配置驱动、超级用户与所需适配器连接）：

```dotenv
DRIVER=~fastapi+~httpx+~websockets
SUPERUSERS=["你的QQ号或平台用户ID"]
SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
```

初始化/升级数据库后启动：

```bash
uv run qinglan-bot db upgrade
uv run qinglan-bot run
```

也可以使用 `python -m qinglan_cli db upgrade` 与 `python -m qinglan_cli run`。

### 作为 NoneBot 项目插件

在已有 NoneBot2 项目中安装 `qinglan-bot`，启用所需适配器（`nonebot-adapter-onebot`、`nonebot-adapter-qq`、`nonebot-adapter-minecraft`），然后在部署前执行数据库迁移：

```bash
qinglan-bot db check
qinglan-bot db upgrade
nb run
```

### PostgreSQL（可选）

```bash
pip install "qinglan-bot[postgres]"
```

```dotenv
SQLALCHEMY_DATABASE_URL=postgresql+psycopg://user:password@host:5432/qinglan
```

也可使用 `postgresql+asyncpg://`。该组合与 SQLite 使用同一套 ORM 模型和 Alembic 迁移。

## 管理命令

默认命令前缀为 `/`，命令别名支持 `mc`。在群聊、QQ 频道中使用前请确保机器人有接收消息权限。

| 命令 | 说明 |
| --- | --- |
| `/mc bind <服务器>` | 将当前群聊/频道绑定到当前已连接的 Minecraft 服务器 |
| `/mc unbind <服务器> --yes` | 确认解绑当前聊天的服务器 |
| `/mc list` | 查看当前聊天绑定的服务器及连接状态 |
| `/mc status` | 查看已连接服务器与当前聊天绑定状态 |
| `/mc help` | 显示帮助 |

### 权限

- OneBot V11 群：群主、管理员或 NoneBot SUPERUSER。
- QQ 官方群：群主、管理员或 SUPERUSER。
- QQ 频道：频道主、管理员、配置的 `guild_admin_roles` 身份组或 SUPERUSER。
- 私聊：仅 SUPERUSER。

## 配置项

配置可通过 NoneBot `.env` / 环境变量提供：

| 配置 | 默认值 | 说明 |
| --- | --- | --- |
| `SQLALCHEMY_DATABASE_URL` | 空（官方 ORM 使用本地数据目录中的 SQLite） | 数据库连接 URL；推荐显式指定文件路径或 PostgreSQL |
| `say_way` | `：` | 平台发言者名称与消息正文之间的间隔 |
| `guild_admin_roles` | `["频道主", "超级管理员"]` | QQ 频道中允许管理绑定的身份组名称 |
| `max_concurrent_deliveries` | `10` | 单次事件并发发送目标数上限（1–50） |

## 迁移与部署

- 在启动 Bot 前执行 `qinglan-bot db upgrade` 或 `python -m qinglan_cli db upgrade`，适合容器非交互入口。
- `qinglan-bot db check` 检查数据库是否已达到最新迁移。
- 检测到旧版 `tb_target_map` 数据库时会中止并提示备份，不会自动迁移或删除旧数据。
- SQLite 连接自动启用外键约束、WAL 与忙等待；数据文件应挂载到持久化卷。

## Docker 部署

默认使用 SQLite 持久化卷：

```bash
cp .env.example .env
# 编辑 .env 填入 SUPERUSERS 和各平台适配器连接配置
docker compose up -d --build
```

使用 PostgreSQL：

```bash
docker compose -f docker-compose.yml -f docker-compose.postgres.yml up -d --build
```

容器启动时默认执行 `qinglan-bot db upgrade` 后再启动 Bot；数据保存在 `/data` 卷中。健康检查使用 `qinglan-bot db check`。

## 开发

```bash
uv sync --all-extras
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

PostgreSQL 集成测试可通过设置 `TEST_DATABASE_URL` 指向测试数据库后运行测试。

## 许可证

本项目使用 [MIT](https://choosealicense.com/licenses/mit/) 许可证。

旧版本 0.1.x 已发布的代码仍保留其当时的授权；0.2.0 为全新重写。
