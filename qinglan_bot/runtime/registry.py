from nonebot import get_bots
from nonebot.adapters.minecraft import Bot as MinecraftBot


class NoneBotServerRegistry:
    def connected_servers(self) -> list[str]:
        return sorted(
            self_id
            for self_id, bot in get_bots().items()
            if isinstance(bot, MinecraftBot)
        )

    def is_connected(self, server_name: str) -> bool:
        bot = get_bots().get(server_name)
        return isinstance(bot, MinecraftBot)
