# 作为 NoneBot2 插件安装

1. 在现有 NoneBot2 项目中安装：

   ```bash
   uv add qinglan-bot
   ```

2. 启用所需适配器：`nonebot-adapter-onebot`、`nonebot-adapter-qq`、`nonebot-adapter-minecraft`，并在配置中设置对应的连接方式。

3. 可选：指定数据库连接。默认由 nonebot-plugin-orm 使用本地数据目录中的 SQLite：

   ```dotenv
   SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
   ```

4. 在部署前执行数据库迁移与检查：

   ```bash
   qinglan-bot db upgrade
   qinglan-bot db check
   ```

5. 启动 NoneBot 项目。若目标服务器已连接，可在群聊或频道中使用 `/mc bind <服务器>` 建立绑定。
