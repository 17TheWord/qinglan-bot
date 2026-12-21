# Docker 部署

青岚Bot 提供 `Dockerfile` 和 Compose 配置。镜像启动时会先执行 `qinglan-bot db upgrade`，再启动 Bot。

## 使用 SQLite（默认）

```bash
cp .env.example .env
# 编辑 .env，至少填写 SUPERUSERS 与平台连接配置
docker compose up -d --build
```

- 默认数据卷：`qinglan-data`，挂载到容器 `/data`
- 默认数据库：`sqlite+aiosqlite:////data/qinglan.db`
- 默认 Web 监听端口：`8080`
- 健康检查：`qinglan-bot db check`

查看日志：

```bash
docker compose logs -f
```

## 使用 PostgreSQL

```bash
docker compose -f docker-compose.yml -f docker-compose.postgres.yml up -d --build
```

PostgreSQL 数据保存在 `qinglan-postgres` 卷中，连接地址由 Compose 覆盖为容器内 PostgreSQL 服务。

## 从 GHCR 拉取镜像

正式版本镜像发布在：

```text
ghcr.io/17theword/qinglan-bot:v0.2.0
ghcr.io/17theword/qinglan-bot:latest
```

也可以将 `docker-compose.yml` 中的 `build: .` 替换为 `image: ghcr.io/17theword/qinglan-bot:v0.2.0`。
