from nonebot import get_bot
from nonebot.adapters.minecraft import Bot as MinecraftBot
from nonebot.adapters.minecraft import Message as MinecraftMessage
from nonebot.adapters.minecraft import MessageSegment as MinecraftMessageSegment
from nonebot.adapters.minecraft import (
    PlayerAchievementEvent,
    PlayerChatEvent,
    PlayerDeathEvent,
    PlayerJoinEvent,
    PlayerQuitEvent,
)
from nonebot.adapters.minecraft.models import Color

from ..core.errors import ServerNotConnectedError
from ..core.models import BridgeMessage

_MEDIA_LABELS = {"image": "图片", "video": "视频", "file": "文件", "share": "分享"}


def message_from_chat_event(event: PlayerChatEvent) -> BridgeMessage:
    return BridgeMessage(
        text=str(event.message),
        sender_name=event.player.nickname,
    )


def message_from_notice_event(
    event: (
        PlayerJoinEvent | PlayerQuitEvent | PlayerDeathEvent | PlayerAchievementEvent
    ),
) -> BridgeMessage | None:
    if isinstance(event, PlayerJoinEvent):
        return BridgeMessage(text=f"{event.player.nickname} 加入了游戏")
    if isinstance(event, PlayerQuitEvent):
        return BridgeMessage(text=f"{event.player.nickname} 离开了游戏")
    if isinstance(event, PlayerDeathEvent):
        death = event.death
        text = getattr(death, "text", None) or f"{event.player.nickname} 死亡了"
        return BridgeMessage(text=str(text))
    if isinstance(event, PlayerAchievementEvent):
        achievement = event.achievement
        translate = getattr(achievement, "translate", None)
        text = getattr(translate, "text", None)
        if not text:
            text = f"{event.player.nickname} 获得了成就({achievement.key})"
        return BridgeMessage(text=str(text))
    return None


def render_minecraft_message(
    message: BridgeMessage, say_way: str = "："
) -> MinecraftMessage:
    segments: list[MinecraftMessageSegment] = []
    if message.reply_author is not None:
        reply_preview = " ".join((message.reply_text or "").split())[:30]
        reply_label = f"[回复 @{message.reply_author}"
        if reply_preview:
            reply_label += f": {reply_preview}"
        reply_label += "] "
        segments.append(
            MinecraftMessageSegment.text(text=reply_label, color=Color.gray)
        )
    if message.sender_name:
        segments.append(
            MinecraftMessageSegment.text(
                text=f"{message.sender_name}{say_way}", color=Color.green
            )
        )
    segments.append(MinecraftMessageSegment.text(text=message.text, color=Color.white))
    for media in message.media:
        label = _MEDIA_LABELS.get(media.kind, media.kind)
        segments.append(
            MinecraftMessageSegment.text(
                text=f" [{label}] {media.url}", color=Color.light_purple
            )
        )
    return MinecraftMessage(segments)


class NoneBotMinecraftGateway:
    def __init__(self, say_way: str = "：") -> None:
        self._say_way = say_way

    async def send_message(self, server_name: str, message: BridgeMessage) -> None:
        try:
            bot = get_bot(server_name)
        except (KeyError, ValueError) as exc:
            raise ServerNotConnectedError(f"服务器 {server_name} 当前未连接") from exc
        if not isinstance(bot, MinecraftBot):
            raise ServerNotConnectedError(f"{server_name} 不是已连接的 Minecraft Bot")
        await bot.send_msg(message=render_minecraft_message(message, self._say_way))
