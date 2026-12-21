from nonebot import on_message, on_notice
from nonebot.adapters import Event
from nonebot.adapters.minecraft import (
    PlayerAchievementEvent,
    PlayerChatEvent,
    PlayerDeathEvent,
    PlayerJoinEvent,
    PlayerQuitEvent,
)

from ..platforms.minecraft import (
    message_from_chat_event,
    message_from_notice_event,
)
from ..runtime.container import get_container


def is_minecraft_chat(event: Event) -> bool:
    return isinstance(event, PlayerChatEvent)


def is_minecraft_notice(event: Event) -> bool:
    return isinstance(
        event,
        (
            PlayerJoinEvent,
            PlayerQuitEvent,
            PlayerDeathEvent,
            PlayerAchievementEvent,
        ),
    )


on_minecraft_message = on_message(
    priority=10,
    block=False,
    rule=is_minecraft_chat,
)
on_minecraft_notice = on_notice(
    priority=10,
    block=False,
    rule=is_minecraft_notice,
)


@on_minecraft_message.handle()
async def handle_minecraft_chat(event: PlayerChatEvent) -> None:
    await get_container().bridge.relay_from_minecraft(
        event.server_name,
        message_from_chat_event(event),
    )


@on_minecraft_notice.handle()
async def handle_minecraft_join(event: PlayerJoinEvent) -> None:
    message = message_from_notice_event(event)
    if message is not None:
        await get_container().bridge.relay_from_minecraft(event.server_name, message)


@on_minecraft_notice.handle()
async def handle_minecraft_quit(event: PlayerQuitEvent) -> None:
    message = message_from_notice_event(event)
    if message is not None:
        await get_container().bridge.relay_from_minecraft(event.server_name, message)


@on_minecraft_notice.handle()
async def handle_minecraft_death(event: PlayerDeathEvent) -> None:
    message = message_from_notice_event(event)
    if message is not None:
        await get_container().bridge.relay_from_minecraft(event.server_name, message)


@on_minecraft_notice.handle()
async def handle_minecraft_achievement(
    event: PlayerAchievementEvent,
) -> None:
    message = message_from_notice_event(event)
    if message is not None:
        await get_container().bridge.relay_from_minecraft(event.server_name, message)
