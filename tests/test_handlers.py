import nonebot
from nonebot.adapters.minecraft import Adapter as MinecraftAdapter
from nonebot.adapters.minecraft import Bot as MinecraftBot
from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
from nonebot.adapters.onebot.v11 import Bot as OneBot
from nonebug import App

from tests.helpers import (
    make_mc_chat_event,
    make_mc_join_event,
    make_onebot_group_event,
    unique_name,
)


async def test_onebot_group_message_is_relayed_to_bound_minecraft(app: App):
    from qinglan_bot.core.models import EndpointRef
    from qinglan_bot.handlers.platform_messages import on_platform_message
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    sent = []

    class RecordingMinecraftBot(MinecraftBot):
        async def send_msg(self, message):
            sent.append(message)

    server = unique_name("Server")
    group_id = 2468135790
    store = SqlAlchemyRouteStore()
    await store.bind(
        EndpointRef(
            adapter="onebot",
            bot_id="123456789",
            scene="group",
            conversation_id=str(group_id),
        ),
        server,
    )

    async with app.test_matcher(on_platform_message) as ctx:
        ctx.create_bot(
            base=RecordingMinecraftBot,
            adapter=nonebot.get_adapter(MinecraftAdapter),
            self_id=server,
        )
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        ctx.receive_event(
            bot,
            make_onebot_group_event(
                "hello from QQ",
                group_id=group_id,
            ),
        )

    assert len(sent) == 1
    assert "TestUser：hello from QQ" in str(sent[0])


async def test_minecraft_chat_and_notice_are_relayed_to_bound_onebot(app: App):
    from qinglan_bot.core.models import EndpointRef
    from qinglan_bot.handlers.minecraft_events import (
        on_minecraft_message,
        on_minecraft_notice,
    )
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    sent = []

    class RecordingOneBot(OneBot):
        async def send_msg(
            self, *, message_type=None, group_id=None, message, **kwargs
        ):
            sent.append((group_id, str(message)))
            return {"message_id": 1}

    server = unique_name("Server")
    group_id = 2468135790
    store = SqlAlchemyRouteStore()
    await store.bind(
        EndpointRef(
            adapter="onebot",
            bot_id="123456789",
            scene="group",
            conversation_id=str(group_id),
        ),
        server,
    )

    async with app.test_matcher(on_minecraft_message) as ctx:
        ctx.create_bot(
            base=MinecraftBot,
            adapter=nonebot.get_adapter(MinecraftAdapter),
            self_id=server,
        )
        one_bot = ctx.create_bot(
            base=RecordingOneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        ctx.receive_event(one_bot, make_mc_chat_event("hello", server_name=server))

    assert sent[-1][0] == group_id
    assert "Steve：hello" in sent[-1][1]

    async with app.test_matcher(on_minecraft_notice) as ctx:
        ctx.create_bot(
            base=MinecraftBot,
            adapter=nonebot.get_adapter(MinecraftAdapter),
            self_id=server,
        )
        one_bot = ctx.create_bot(
            base=RecordingOneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        ctx.receive_event(one_bot, make_mc_join_event(server_name=server))

    assert sent[-1][0] == group_id
    assert sent[-1][1] == "Steve 加入了游戏"
