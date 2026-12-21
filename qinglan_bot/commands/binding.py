from nonebot.adapters import Bot, Event
from nonebot_plugin_alconna import AlconnaMatcher

from ..core.errors import BridgeError
from ..platforms.dispatch import endpoint_ref_from_platform_event
from ..runtime.container import get_container
from .permissions import PERMISSION_DENIED, is_bridge_admin


async def handle_bind(
    matcher: AlconnaMatcher, bot: Bot, event: Event, server: str
) -> None:
    if not await is_bridge_admin(bot, event):
        await matcher.finish(PERMISSION_DENIED)
    endpoint = endpoint_ref_from_platform_event(bot, event)  # type: ignore[arg-type]
    if endpoint is None:
        await matcher.finish("当前聊天类型不支持动态绑定")
    try:
        await get_container().admin.bind(endpoint, server)
    except BridgeError as exc:
        await matcher.finish(str(exc))
    await matcher.finish(f"已绑定服务器 {server.strip()}")


async def handle_unbind(
    matcher: AlconnaMatcher,
    bot: Bot,
    event: Event,
    server: str,
    confirm: str,
) -> None:
    if not await is_bridge_admin(bot, event):
        await matcher.finish(PERMISSION_DENIED)
    if confirm != "--yes":
        await matcher.finish("请附加 --yes 确认解绑：/mc unbind <服务器> --yes")
    endpoint = endpoint_ref_from_platform_event(bot, event)  # type: ignore[arg-type]
    if endpoint is None:
        await matcher.finish("当前聊天类型不支持动态绑定")
    try:
        await get_container().admin.unbind(endpoint, server)
    except BridgeError as exc:
        await matcher.finish(str(exc))
    await matcher.finish(f"已解绑服务器 {server.strip()}")
