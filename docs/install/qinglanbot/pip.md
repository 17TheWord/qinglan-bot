# 使用 uv 或 pip 安装

1. 准备一个空目录存放 Bot 配置与数据，并安装 Python 3.12 及以上版本（推荐 3.14）。

2. 创建并激活虚拟环境，然后安装青岚Bot：

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   # Windows: .venv\Scripts\activate
   pip install qinglan-bot
   ```

   使用 uv 也可以：

   ```bash
   uv venv
   uv pip install qinglan-bot
   ```

3. 在目录中创建 `.env`，至少配置 NoneBot 驱动、超级用户和数据库：

   ```dotenv
   DRIVER=~fastapi+~httpx+~websockets
   HOST=0.0.0.0
   PORT=8080
   SUPERUSERS=["你的平台用户ID"]
   SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
   ```

   然后按 [平台连接配置](../platforms.html) 配置 OneBot V11、QQ 官方或 Minecraft 连接。

4. 初始化数据库并启动：

   ```bash
   qinglan-bot db upgrade
   qinglan-bot db check
   qinglan-bot run
   ```

   也可以使用 `python -m qinglan_cli db upgrade` 等模块命令。

5. 在已连接的群聊或 QQ 频道中发送 `/mc help` 查看管理命令。
