import nonebot
from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
from nonebot.adapters.onebot.v11 import Bot as OneBot
from nonebot.adapters.qq import Adapter as QQAdapter
from nonebot.adapters.qq import Bot as QQBot
from nonebot.adapters.qq.config import BotInfo
from nonebug import App


def make_endpoint(adapter: str, bot_id: str, scene: str, conversation_id: str):
    from datetime import UTC, datetime

    from qinglan_bot.core.models import Endpoint

    now = datetime.now(UTC)
    return Endpoint(
        id=1,
        adapter=adapter,
        bot_id=bot_id,
        scene=scene,
        conversation_id=conversation_id,
        display_name=None,
        created_at=now,
        updated_at=now,
    )


async def test_alconna_gateway_formats_and_sends_onebot(app: App):
    from qinglan_bot.core.models import BridgeMessage
    from qinglan_bot.platforms.alconna_adapter import AlconnaPlatformGateway

    calls = []

    class RecordingOneBot(OneBot):
        async def send_msg(
            self, *, message_type=None, group_id=None, message, **kwargs
        ):
            calls.append((message_type, group_id, message))
            return {"message_id": 1}

    async with app.test_api():
        adapter = nonebot.get_adapter(OneBotAdapter)
        bot = RecordingOneBot(adapter, "ob-bot")
        adapter.bot_connect(bot)
        try:
            await AlconnaPlatformGateway("：").send(
                make_endpoint("onebot", "ob-bot", "group", "123456"),
                BridgeMessage(text="hello", sender_name="Alice"),
            )
        finally:
            adapter.bot_disconnect(bot)

    assert calls[0][0] == "group"
    assert calls[0][1] == 123456
    assert str(calls[0][2]) == "Alice：hello"


async def test_alconna_gateway_sends_qq_group_and_channel(app: App):
    from qinglan_bot.core.models import BridgeMessage
    from qinglan_bot.platforms.alconna_adapter import AlconnaPlatformGateway

    calls = []

    class RecordingQQBot(QQBot):
        async def send_to_group(self, *, group_openid, message, **kwargs):
            calls.append(("group", group_openid, message, kwargs))
            return None

        async def send_to_channel(self, *, channel_id, message, **kwargs):
            calls.append(("channel", channel_id, message, kwargs))
            return None

    async with app.test_api():
        adapter = nonebot.get_adapter(QQAdapter)
        bot = RecordingQQBot(
            adapter,
            "qq-bot",
            BotInfo(id="qq-bot", token="token", secret="secret"),
        )
        adapter.bot_connect(bot)
        try:
            gateway = AlconnaPlatformGateway("：")
            await gateway.send(
                make_endpoint("qq", "qq-bot", "group", "group-openid"),
                BridgeMessage(text="hello", sender_name="Alice"),
            )
            await gateway.send(
                make_endpoint("qq", "qq-bot", "channel", "channel-id"),
                BridgeMessage(text="world", sender_name="Bob"),
            )
        finally:
            adapter.bot_disconnect(bot)

    assert calls[0][0] == "group"
    assert calls[0][1] == "group-openid"
    assert calls[0][2].extract_plain_text() == "Alice：hello"
    assert calls[1][0] == "channel"
    assert calls[1][1] == "channel-id"
    assert calls[1][2].extract_plain_text() == "Bob：world"
