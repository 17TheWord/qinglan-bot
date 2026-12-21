# 作为 NoneBot2 插件安装

1. 在现有 NoneBot2 项目中安装青岚Bot（Python 3.12+）：

   ```bash
   uv add qinglan-bot
   # 或使用 nb-cli
   nb plugin install qinglan-bot
   ```

2. 确认项目中已启用所需平台适配器：

   - `nonebot-adapter-onebot`（OneBot V11）
   - `nonebot-adapter-qq`（QQ 官方）
   - `nonebot-adapter-minecraft`（Minecraft）

   平台连接方式见 [平台连接配置](../platforms.html)。

3. 可选：指定数据库连接。默认由 nonebot-plugin-orm 使用插件本地数据目录中的 SQLite：

   ```dotenv
   SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
   ```

4. 在部署前执行数据库迁移与检查：

   ```bash
   qinglan-bot db upgrade
   qinglan-bot db check
   ```

5. 启动 NoneBot 项目。若目标 Minecraft 服务器已连接，可在群聊或频道中使用 `/mc bind <服务器>` 建立绑定。
