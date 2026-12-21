from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq import GroupMessageCreateEvent as QQGroupMessageCreateEvent
from nonebot.adapters.qq import GuildMessageEvent as QQGuildMessageEvent

from ..core.models import BridgeMessage, EndpointRef, MediaRef
from .common import normalize_url

_MEDIA_TYPES = {"image": "image", "video": "video", "share": "share"}


def endpoint_ref_from_event(
    bot: QQBot,
    event: QQGroupMessageCreateEvent | QQGuildMessageEvent,
) -> EndpointRef:
    if isinstance(event, QQGuildMessageEvent):
        return EndpointRef(
            adapter="qq",
            bot_id=bot.self_id,
            scene="channel",
            conversation_id=str(event.channel_id),
            display_name=str(event.channel_id),
        )
    return EndpointRef(
        adapter="qq",
        bot_id=bot.self_id,
        scene="group",
        conversation_id=str(event.group_openid),
        display_name=str(event.group_openid),
    )


def bridge_message_from_event(
    event: QQGroupMessageCreateEvent | QQGuildMessageEvent,
) -> BridgeMessage:
    text_parts: list[str] = []
    mentions: list[str] = []
    media: list[MediaRef] = []

    for segment in event.get_message():
        if segment.type == "text":
            text_parts.append(str(segment.data.get("text", "")))
        elif segment.type == "mention_user":
            user_id = str(segment.data.get("user_id", "未知用户"))
            label = f"@{user_id}"
            text_parts.append(label)
            mentions.append(label)
        elif segment.type == "mention_everyone":
            label = "@全体成员"
            text_parts.append(label)
            mentions.append(label)
        elif segment.type == "mention_channel":
            channel_id = str(segment.data.get("channel_id", "未知频道"))
            text_parts.append(f"#{channel_id}")
        elif segment.type in _MEDIA_TYPES:
            kind = _MEDIA_TYPES[segment.type]
            url = str(segment.data.get("url") or segment.data.get("file") or "")
            label = {"image": "图片", "video": "视频", "share": "分享"}[kind]
            text_parts.append(f"[{label}]")
            if url:
                media.append(MediaRef(kind=kind, url=normalize_url(url)))
        elif segment.type == "attachment":
            url = str(segment.data.get("url") or "")
            text_parts.append("[附件]")
            if url:
                media.append(MediaRef(kind="file", url=normalize_url(url)))
        elif segment.type in {"face", "emoji"}:
            text_parts.append("[表情]")
        elif segment.type == "record":
            text_parts.append("[语音]")
        elif segment.type != "reply":
            text_parts.append(f"[未知消息类型 {segment.type}]")

    author = event.author
    if isinstance(event, QQGroupMessageCreateEvent):
        sender_name = str(author.username or author.member_openid or event.author.id)
    else:
        sender_name = str(author.username or author.id)

    reply_author = None
    reply_text = None
    reply = getattr(event, "reply", None)
    if reply is not None:
        reply_author = str(
            getattr(getattr(reply, "author", None), "username", None) or "未知名称"
        )
        reply_text = str(getattr(reply, "content", "") or "")

    return BridgeMessage(
        text="".join(text_parts),
        sender_name=sender_name,
        mentions=tuple(mentions),
        media=tuple(media),
        reply_author=reply_author,
        reply_text=reply_text,
    )
