from nonebot.adapters import Bot, Event
from nonebot_plugin_alconna import AlconnaMatcher

from ..platforms.dispatch import endpoint_ref_from_platform_event
from ..runtime.container import get_container

HELP_TEXT = """青岚 Bot 互通管理命令：
/mc bind <服务器> — 将当前群聊或频道绑定到服务器
/mc unbind <服务器> --yes — 确认解绑服务器
/mc list — 查看当前聊天绑定的服务器
/mc status — 查看服务器连接与绑定状态
/mc help — 显示本帮助"""


async def handle_list(matcher: AlconnaMatcher, bot: Bot, event: Event) -> None:
    endpoint = endpoint_ref_from_platform_event(bot, event)  # type: ignore[arg-type]
    if endpoint is None:
        await matcher.finish("当前聊天类型不支持动态绑定")
    bindings = await get_container().admin.list_bindings(endpoint)
    if not bindings:
        await matcher.finish("当前聊天尚未绑定任何服务器")
    lines = ["当前聊天已绑定服务器："]
    for binding in bindings:
        state = "已连接" if binding.connected else "未连接"
        lines.append(f"- {binding.server_name}（{state}）")
    await matcher.finish("\n".join(lines))


async def handle_status(matcher: AlconnaMatcher, bot: Bot, event: Event) -> None:
    container = get_container()
    connected = container.registry.connected_servers()
    lines = [
        "已连接的 Minecraft 服务器：" + ("、".join(connected) if connected else "无")
    ]
    endpoint = endpoint_ref_from_platform_event(bot, event)  # type: ignore[arg-type]
    if endpoint is not None:
        bindings = await container.admin.list_bindings(endpoint)
        if bindings:
            lines.append("当前聊天绑定：")
            for binding in bindings:
                state = "已连接" if binding.connected else "未连接"
                lines.append(f"- {binding.server_name}（{state}）")
        else:
            lines.append("当前聊天尚未绑定服务器")
    await matcher.finish("\n".join(lines))


async def handle_help(matcher: AlconnaMatcher) -> None:
    await matcher.finish(HELP_TEXT)
