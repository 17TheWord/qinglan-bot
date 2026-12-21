from types import SimpleNamespace

from nonebot.adapters.onebot.v11 import MessageSegment as OneBotSegment
from nonebot.adapters.qq import Message as QQMessage
from nonebot.adapters.qq import MessageSegment as QQSegment

from tests.helpers import (
    make_mc_chat_event,
    make_mc_join_event,
    make_onebot_group_event,
    make_qq_group_event,
    make_qq_guild_event,
)


async def test_parse_onebot_message_preserves_mentions_media_and_reply():
    from qinglan_bot.platforms.onebot import (
        bridge_message_from_event,
        endpoint_ref_from_event,
    )

    event = make_onebot_group_event(
        [
            OneBotSegment.text("hello "),
            OneBotSegment.at("all"),
            OneBotSegment.image("https://example.com/image.png"),
        ]
    )
    bot = SimpleNamespace(self_id="ob-bot")
    ref = endpoint_ref_from_event(bot, event)  # type: ignore[arg-type]
    assert ref.adapter == "onebot"
    assert ref.scene == "group"
    assert ref.conversation_id == "1234567890"

    parsed = bridge_message_from_event(event)
    assert parsed.text == "hello @全体成员[图片]"
    assert parsed.sender_name == "TestUser"
    assert parsed.mentions == ("@全体成员",)
    assert len(parsed.media) == 1
    assert parsed.media[0].kind == "image"
    assert parsed.media[0].url == "https://example.com/image.png"


async def test_parse_qq_group_and_guild_messages():
    from qinglan_bot.platforms.qq import (
        bridge_message_from_event,
        endpoint_ref_from_event,
    )

    group_event = make_qq_group_event("hello")
    group_event.message = QQMessage(
        [
            QQSegment.text("hello "),
            QQSegment.mention_user("222"),
            QQSegment.image("https://example.com/a.png"),
        ]
    )
    group_parsed = bridge_message_from_event(group_event)
    assert group_parsed.text == "hello @222[图片]"
    assert group_parsed.sender_name == "QQGroupUser"
    assert group_parsed.media[0].url == "https://example.com/a.png"

    guild_event = make_qq_guild_event("world")
    guild_event.message = QQMessage(
        [QQSegment.text("world "), QQSegment.mention_everyone()]
    )
    guild_parsed = bridge_message_from_event(guild_event)
    assert guild_parsed.text == "world @全体成员"

    class FakeQQBot:
        self_id = "qq-bot"

    guild_ref = endpoint_ref_from_event(FakeQQBot(), guild_event)  # type: ignore[arg-type]
    group_ref = endpoint_ref_from_event(FakeQQBot(), group_event)  # type: ignore[arg-type]
    assert guild_ref.scene == "channel"
    assert guild_ref.conversation_id == "channel-id"
    assert group_ref.scene == "group"
    assert group_ref.conversation_id == "group-openid"


async def test_minecraft_message_rendering_and_notices():
    from qinglan_bot.core.models import BridgeMessage, MediaRef
    from qinglan_bot.platforms.minecraft import (
        message_from_chat_event,
        message_from_notice_event,
        render_minecraft_message,
    )

    chat = message_from_chat_event(make_mc_chat_event("hello"))
    assert chat.text == "hello"
    assert chat.sender_name == "Steve"

    join = message_from_notice_event(make_mc_join_event())
    assert join is not None
    assert join.text == "Steve 加入了游戏"

    rendered = render_minecraft_message(
        BridgeMessage(
            text="hello",
            sender_name="Alice",
            reply_author="Bob",
            reply_text="previous",
            media=(MediaRef(kind="image", url="https://example.com/a.png"),),
        ),
        "：",
    )
    text = str(rendered)
    assert "[回复 @Bob: previous]" in text
    assert "Alice：hello" in text
    assert "[图片] https://example.com/a.png" in text
