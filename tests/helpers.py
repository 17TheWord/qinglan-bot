import time
from uuid import uuid4

from nonebot.adapters.minecraft import Message as MinecraftMessage
from nonebot.adapters.minecraft import (
    Player,
    PlayerChatEvent,
    PlayerJoinEvent,
)
from nonebot.adapters.onebot.v11 import Message as OneBotMessage
from nonebot.adapters.onebot.v11 import MessageSegment as OneBotSegment
from nonebot.adapters.onebot.v11.event import (
    GroupMessageEvent as OneBotGroupMessageEvent,
)
from nonebot.adapters.onebot.v11.event import Sender as OneBotSender
from nonebot.adapters.qq import GroupMessageCreateEvent as QQGroupMessageCreateEvent
from nonebot.adapters.qq import GuildMessageEvent as QQGuildMessageEvent
from nonebot.adapters.qq import Message as QQMessage
from nonebot.adapters.qq.event import EventType
from nonebot.adapters.qq.models import GroupMemberAuthor
from nonebot.adapters.qq.models import User as QQUser


def unique_name(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8]}"


def make_onebot_group_event(
    message: str | list[OneBotSegment] = "hello",
    *,
    role: str = "member",
    user_id: int = 111111111,
    group_id: int = 1234567890,
    self_id: int = 123456789,
) -> OneBotGroupMessageEvent:
    parsed = OneBotMessage(message)
    return OneBotGroupMessageEvent(
        group_id=group_id,
        self_id=self_id,
        post_type="message",
        sub_type="normal",
        message_type="group",
        font=0,
        user_id=user_id,
        message_id=1,
        message=parsed,
        original_message=parsed,
        raw_message=str(parsed),
        sender=OneBotSender(user_id=user_id, nickname="TestUser", role=role),
        time=int(time.time()),
    )


def make_qq_group_event(
    message: str,
    *,
    group_openid: str = "group-openid",
    member_openid: str = "member-openid",
    username: str = "QQGroupUser",
    member_role: str = "member",
) -> QQGroupMessageCreateEvent:
    qq_message = QQMessage(message)
    return QQGroupMessageCreateEvent(
        id="1",
        group_id="group-id",
        group_openid=group_openid,
        author=GroupMemberAuthor(
            id="author-id",
            bot=False,
            member_openid=member_openid,
            member_role=member_role,  # type: ignore[arg-type]
            username=username,
        ),
        __type__=EventType.GROUP_MESSAGE_CREATE,
        content=message,
        timestamp=str(int(time.time())),
        message=qq_message,
        original_message=qq_message,
    )


def make_qq_guild_event(
    message: str,
    *,
    channel_id: str = "channel-id",
    guild_id: str = "guild-id",
    username: str = "QQGuildUser",
) -> QQGuildMessageEvent:
    qq_message = QQMessage(message)
    return QQGuildMessageEvent(
        id="1",
        channel_id=channel_id,
        guild_id=guild_id,
        author=QQUser(id="111111", username=username),
        __type__=EventType.MESSAGE_CREATE,
        content=message,
        message=qq_message,
        original_message=qq_message,
    )


def make_mc_chat_event(
    text: str = "hello", *, server_name: str = "Server"
) -> PlayerChatEvent:
    return PlayerChatEvent(
        timestamp=0,
        post_type="message",
        event_name="PlayerChatEvent",
        server_name=server_name,
        server_version="1.20.1",
        server_type="spigot",
        sub_type="player_chat",
        player=Player(nickname="Steve"),
        message=MinecraftMessage(text),
    )


def make_mc_join_event(server_name: str = "Server") -> PlayerJoinEvent:
    return PlayerJoinEvent(
        timestamp=0,
        post_type="notice",
        event_name="PlayerJoinEvent",
        server_name=server_name,
        server_version="1.20.1",
        server_type="spigot",
        sub_type="player_join",
        player=Player(nickname="Steve"),
    )
