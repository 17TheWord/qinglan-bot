from nonebot.adapters import Bot, Event
from nonebot_plugin_alconna import AlconnaMatcher

from . import status as status
from .binding import handle_bind, handle_unbind
from .registry import mc
from .status import handle_help, handle_list, handle_status


@mc.handle()
async def dispatch_command(
    matcher: AlconnaMatcher,
    bot: Bot,
    event: Event,
) -> None:
    tokens = event.get_plaintext().strip().split()
    action = tokens[1].lower() if len(tokens) > 1 else ""
    if action == "bind" and len(tokens) >= 3:
        await handle_bind(matcher, bot, event, tokens[2])
    elif action == "unbind" and len(tokens) >= 3:
        confirm = tokens[3] if len(tokens) >= 4 else ""
        await handle_unbind(matcher, bot, event, tokens[2], confirm)
    elif action == "list":
        await handle_list(matcher, bot, event)
    elif action == "status":
        await handle_status(matcher, bot, event)
    elif action == "help":
        await handle_help(matcher)
    else:
        await handle_help(matcher)


__all__ = ["mc", "status"]
