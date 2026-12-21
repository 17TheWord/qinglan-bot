from nonebot import logger
from nonebot.adapters import Bot, Event
from nonebot.adapters.onebot.v11 import GroupMessageEvent as OneBotGroupMessageEvent
from nonebot.adapters.qq import GUILD_ADMIN as QQ_GUILD_ADMIN
from nonebot.adapters.qq import GUILD_OWNER as QQ_GUILD_OWNER
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import GroupMessageCreateEvent as QQGroupMessageCreateEvent
from nonebot.adapters.qq import GuildMessageEvent as QQGuildMessageEvent
from nonebot.permission import SUPERUSER

from ..config import plugin_config

PERMISSION_DENIED = "你没有权限管理此聊天的服务器绑定"


async def is_bridge_admin(bot: Bot, event: Event) -> bool:
    if await SUPERUSER(bot, event):
        return True
    if isinstance(event, OneBotGroupMessageEvent):
        return event.sender.role in {"owner", "admin"}
    if isinstance(event, QQGroupMessageCreateEvent):
        return event.author.member_role in {"owner", "admin"}
    if isinstance(event, QQGuildMessageEvent):
        if await (QQ_GUILD_ADMIN | QQ_GUILD_OWNER)(bot, event):
            return True
        if isinstance(bot, QQBot) and event.member is not None and event.member.roles:
            try:
                roles_data = await bot.get_guild_roles(guild_id=event.guild_id)
            except Exception as exc:
                logger.warning(f"获取频道身份组失败: {exc!r}")
                return False
            allowed_names = set(plugin_config.guild_admin_roles)
            member_role_ids = set(event.member.roles)
            return any(
                role.id in member_role_ids and role.name in allowed_names
                for role in roles_data.roles
            )
    return False
