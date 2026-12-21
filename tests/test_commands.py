import nonebot
from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
from nonebot.adapters.onebot.v11 import Bot as OneBot
from nonebug import App

from tests.helpers import make_onebot_group_event, unique_name


async def test_help_command(app: App):
    from qinglan_bot.commands.registry import mc
    from qinglan_bot.commands.status import HELP_TEXT

    async with app.test_matcher(mc) as ctx:
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        event = make_onebot_group_event("/mc help")
        ctx.receive_event(bot, event)
        ctx.should_call_send(event, HELP_TEXT, bot=bot)
        ctx.should_finished(mc)


async def test_non_admin_cannot_bind(app: App):
    from qinglan_bot.commands.permissions import PERMISSION_DENIED
    from qinglan_bot.commands.registry import mc

    async with app.test_matcher(mc) as ctx:
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        event = make_onebot_group_event("/mc bind SomeServer", role="member")
        ctx.receive_event(bot, event)
        ctx.should_call_send(event, PERMISSION_DENIED, bot=bot)
        ctx.should_finished(mc)


async def test_admin_can_bind_list_and_unbind(app: App):
    from nonebot.adapters.minecraft import Adapter as MinecraftAdapter
    from nonebot.adapters.minecraft import Bot as MinecraftBot

    from qinglan_bot.commands.registry import mc
    from qinglan_bot.core.models import EndpointRef
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    server = unique_name("Server")
    conversation_id = "2468135790"
    ref = EndpointRef(
        adapter="onebot",
        bot_id="123456789",
        scene="group",
        conversation_id=conversation_id,
    )

    async with app.test_matcher(mc) as ctx:
        ctx.create_bot(
            base=MinecraftBot,
            adapter=nonebot.get_adapter(MinecraftAdapter),
            self_id=server,
        )
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        bind_event = make_onebot_group_event(
            f"/mc bind {server}",
            role="admin",
            group_id=int(conversation_id),
        )
        ctx.receive_event(bot, bind_event)
        ctx.should_call_send(bind_event, f"已绑定服务器 {server}", bot=bot)
        ctx.should_finished(mc)

    store = SqlAlchemyRouteStore()
    assert await store.list_servers(ref) == [server]

    missing_confirm = make_onebot_group_event(
        f"/mc unbind {server}",
        role="admin",
        group_id=int(conversation_id),
    )
    async with app.test_matcher(mc) as ctx:
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        ctx.receive_event(bot, missing_confirm)
        ctx.should_call_send(
            missing_confirm,
            "请附加 --yes 确认解绑：/mc unbind <服务器> --yes",
            bot=bot,
        )
        ctx.should_finished(mc)

    unlink_event = make_onebot_group_event(
        f"/mc unbind {server} --yes",
        role="admin",
        group_id=int(conversation_id),
    )
    async with app.test_matcher(mc) as ctx:
        bot = ctx.create_bot(
            base=OneBot,
            adapter=nonebot.get_adapter(OneBotAdapter),
            self_id="123456789",
        )
        ctx.receive_event(bot, unlink_event)
        ctx.should_call_send(unlink_event, f"已解绑服务器 {server}", bot=bot)
        ctx.should_finished(mc)

    assert await store.list_servers(ref) == []
