from nonebot.adapters.onebot.v11 import Bot as OneBot
from nonebot.adapters.onebot.v11 import GroupMessageEvent as OneBotGroupMessageEvent

from ..core.models import BridgeMessage, EndpointRef, MediaRef
from .common import normalize_url

_MEDIA_TYPES = {"image": "image", "video": "video", "share": "share"}


def endpoint_ref_from_event(bot: OneBot, event: OneBotGroupMessageEvent) -> EndpointRef:
    return EndpointRef(
        adapter="onebot",
        bot_id=bot.self_id,
        scene="group",
        conversation_id=str(event.group_id),
        display_name=str(event.group_id),
    )


def bridge_message_from_event(event: OneBotGroupMessageEvent) -> BridgeMessage:
    text_parts: list[str] = []
    mentions: list[str] = []
    media: list[MediaRef] = []

    for segment in event.message:
        if segment.type == "text":
            text_parts.append(str(segment.data.get("text", "")))
        elif segment.type == "at":
            target = str(segment.data.get("qq", ""))
            label = "@全体成员" if target == "all" else f"@{target}"
            text_parts.append(label)
            mentions.append(label)
        elif segment.type in _MEDIA_TYPES:
            kind = _MEDIA_TYPES[segment.type]
            url = str(segment.data.get("url") or segment.data.get("file") or "")
            label = {"image": "图片", "video": "视频", "share": "分享"}[kind]
            text_parts.append(f"[{label}]")
            if url:
                media.append(MediaRef(kind=kind, url=normalize_url(url)))
        elif segment.type == "face":
            text_parts.append("[表情]")
        elif segment.type == "record":
            text_parts.append("[语音]")
        else:
            text_parts.append(f"[未知消息类型 {segment.type}]")

    sender = event.sender
    sender_name = str(
        sender.card or sender.nickname or getattr(sender, "user_id", event.user_id)
    )
    reply_author = None
    reply_text = None
    reply = getattr(event, "reply", None)
    if reply is not None:
        reply_sender = getattr(reply, "sender", None)
        reply_author = str(
            getattr(reply_sender, "card", "")
            or getattr(reply_sender, "nickname", "")
            or "未知名称"
        )
        reply_text = str(getattr(reply, "message", "") or "")

    return BridgeMessage(
        text="".join(text_parts),
        sender_name=sender_name,
        mentions=tuple(mentions),
        media=tuple(media),
        reply_author=reply_author,
        reply_text=reply_text,
    )
