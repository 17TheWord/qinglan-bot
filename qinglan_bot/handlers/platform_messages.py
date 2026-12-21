from nonebot import on_message
from nonebot.adapters import Bot, Event

from ..platforms.dispatch import (
    bridge_message_from_platform_event,
    endpoint_ref_from_platform_event,
    is_platform_message_event,
)
from ..runtime.container import get_container

on_platform_message = on_message(
    priority=10,
    block=False,
    rule=is_platform_message_event,
)


@on_platform_message.handle()
async def handle_platform_message(bot: Bot, event: Event) -> None:
    endpoint = endpoint_ref_from_platform_event(bot, event)  # type: ignore[arg-type]
    if endpoint is None:
        return
    message = bridge_message_from_platform_event(event)  # type: ignore[arg-type]
    if message is None:
        return
    await get_container().bridge.relay_from_platform(endpoint, message)
