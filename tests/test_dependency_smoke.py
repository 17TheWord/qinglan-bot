from nonebug import App


async def test_dependency_smoke_plugin_storage_and_unimessage(app: App):
    import nonebot
    from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
    from nonebot.adapters.onebot.v11 import Bot as OneBot
    from nonebot_plugin_alconna import Target, UniMessage
    from nonebot_plugin_alconna.uniseg.constraint import (
        SupportAdapter,
        SupportScope,
    )

    from qinglan_bot.core.models import EndpointRef
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore
    from qinglan_bot.platforms.alconna_adapter import endpoint_to_target

    store = SqlAlchemyRouteStore()
    ref = EndpointRef(
        adapter="onebot",
        bot_id="123456789",
        scene="group",
        conversation_id="1234567890",
    )
    await store.bind(ref, "Server")

    endpoints = await store.endpoints_for_server("Server")
    assert len(endpoints) == 1
    endpoint = endpoints[0]
    target = endpoint_to_target(endpoint)
    assert isinstance(target, Target)
    assert target.adapter is SupportAdapter.onebot11
    assert target.scope is SupportScope.qq_client

    restored_target = Target.load(target.dump())
    assert restored_target == target

    calls = []

    class RecordingOneBot(OneBot):
        async def send_msg(
            self, *, message_type=None, group_id=None, message, **kwargs
        ):
            calls.append(
                {
                    "message_type": message_type,
                    "group_id": group_id,
                    "message": message,
                }
            )
            return {"message_id": 1}

    async with app.test_api():
        adapter = nonebot.get_adapter(OneBotAdapter)
        bot = RecordingOneBot(adapter, "123456789")
        adapter.bot_connect(bot)
        try:
            await UniMessage("ping").send(target=target)
        finally:
            adapter.bot_disconnect(bot)

    assert calls[0]["group_id"] == 1234567890
    assert str(calls[0]["message"]) == "ping"
