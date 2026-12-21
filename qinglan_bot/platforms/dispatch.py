from nonebot.adapters import Bot, Event
from nonebot.adapters.onebot.v11 import Bot as OneBot
from nonebot.adapters.onebot.v11 import GroupMessageEvent as OneBotGroupMessageEvent
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import GroupMessageCreateEvent as QQGroupMessageCreateEvent
from nonebot.adapters.qq import GuildMessageEvent as QQGuildMessageEvent

from ..core.models import BridgeMessage, EndpointRef
from . import onebot, qq

PlatformEvent = (
    OneBotGroupMessageEvent | QQGroupMessageCreateEvent | QQGuildMessageEvent
)


def is_platform_message_event(event: Event) -> bool:
    return isinstance(
        event,
        (
            OneBotGroupMessageEvent,
            QQGroupMessageCreateEvent,
            QQGuildMessageEvent,
        ),
    )


def endpoint_ref_from_platform_event(
    bot: Bot, event: PlatformEvent
) -> EndpointRef | None:
    if isinstance(event, OneBotGroupMessageEvent) and isinstance(bot, OneBot):
        return onebot.endpoint_ref_from_event(bot, event)
    if isinstance(
        event, QQGroupMessageCreateEvent | QQGuildMessageEvent
    ) and isinstance(bot, QQBot):
        return qq.endpoint_ref_from_event(bot, event)
    return None


def bridge_message_from_platform_event(event: PlatformEvent) -> BridgeMessage | None:
    if isinstance(event, OneBotGroupMessageEvent):
        return onebot.bridge_message_from_event(event)
    if isinstance(event, QQGroupMessageCreateEvent | QQGuildMessageEvent):
        return qq.bridge_message_from_event(event)
    return None
