from nonebot.adapters import Event
from nonebot_plugin_alconna import Alconna, Args, Subcommand, on_alconna

from ..platforms.dispatch import is_platform_message_event

COMMAND_NAMES = ("mc", "mcqq")


def platform_command_rule(event: Event) -> bool:
    return is_platform_message_event(event)


mc = on_alconna(
    Alconna(
        "mc",
        Subcommand("bind", Args["server", str]),
        Subcommand("unbind", Args["server", str]["confirm?", str]),
        Subcommand("list"),
        Subcommand("status"),
        Subcommand("help"),
    ),
    rule=platform_command_rule,
    aliases=set(COMMAND_NAMES),
    priority=5,
    block=True,
    use_cmd_start=True,
)
