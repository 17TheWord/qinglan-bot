# 使用 uv 或 pip 安装

1. 准备一个空目录存放 Bot 配置与数据，并安装 Python 3.12 及以上版本（推荐 3.14）。

2. 安装青岚Bot：

   ```bash
   uv add qinglan-bot
   ```

   或：

   ```bash
   pip install qinglan-bot
   ```

3. 在目录中创建 `.env`，配置 NoneBot 驱动、超级用户与适配器连接。示例：

   ```dotenv
   DRIVER=~fastapi+~httpx+~websockets
   SUPERUSERS=["你的QQ号"]
   SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
   ```

   在配置中启用对应的 OneBot V11 / QQ / Minecraft 适配器并连接 Minecraft 端。

4. 初始化数据库并启动：

   ```bash
   uv run qinglan-bot db upgrade
   uv run qinglan-bot run
   ```

5. 在已连接的群聊或 QQ 频道中发送 `/mc help` 查看管理命令。
