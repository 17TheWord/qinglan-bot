from pathlib import Path

from nonebot import require
from nonebot.plugin import PluginMetadata

require("nonebot_plugin_orm")
require("nonebot_plugin_alconna")

from nonebot_plugin_orm import plugin_config as orm_config

from .config import Config
from .runtime.database import configure_database, reject_legacy_database

configure_database()
reject_legacy_database(orm_config.sqlalchemy_database_url)
orm_config.alembic_version_locations = {
    "qinglan_bot": Path(__file__).parent / "migrations"
}

__plugin_meta__ = PluginMetadata(
    name="青岚Bot",
    description="基于NoneBot2与鹊桥的Minecraft Server消息互通机器人",
    homepage="https://github.com/17TheWord/qinglan-bot",
    usage="在已绑定服务器互通聊天中使用 /mc help 查看管理命令",
    config=Config,
    type="application",
    supported_adapters={
        "nonebot.adapters.onebot.v11",
        "nonebot.adapters.qq",
        "nonebot.adapters.minecraft",
    },
)

from . import commands as commands
from . import handlers as handlers
