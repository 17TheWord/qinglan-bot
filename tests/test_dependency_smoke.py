import asyncio


def test_dependency_smoke_plugin_storage_and_unimessage():
    import nonebot
    from nonebot.adapters.minecraft import Adapter as MinecraftAdapter
    from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
    from nonebot.adapters.qq import Adapter as QQAdapter

    driver = nonebot.get_driver()
    driver.register_adapter(MinecraftAdapter)
    driver.register_adapter(OneBotAdapter)
    driver.register_adapter(QQAdapter)

    loaded_plugins = nonebot.load_from_toml("pyproject.toml")
    assert "qinglan_bot" in {plugin.name for plugin in loaded_plugins}

    from async_asgi_testclient import TestClient
    from nonebot.adapters.onebot.v11 import Adapter as OBAdapter
    from nonebot.adapters.onebot.v11 import Bot as OneBot
    from nonebot_plugin_alconna import Target, UniMessage
    from nonebot_plugin_alconna.uniseg.constraint import SupportAdapter, SupportScope

    async def scenario():
        lifespan = TestClient(driver.asgi)
        await lifespan.__aenter__()
        try:
            from qinglan_bot.service import target_service

            target = Target(
                id="1234567890",
                self_id="123456789",
                adapter=SupportAdapter.onebot11,
                platform="qq",
                scope=SupportScope.qq_client,
            )
            restored_target = Target.load(target.dump())
            assert restored_target == target

            await target_service.add_mapping("Server", target)
            assert target_service.get_servers(restored_target) == {"Server"}
            await target_service.remove_mapping("Server", target)
            assert target_service.get_servers(restored_target) == set()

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
                            "kwargs": kwargs,
                        }
                    )
                    return {"message_id": 1}

            adapter = nonebot.get_adapter(OBAdapter)
            bot = RecordingOneBot(adapter, "123456789")
            adapter.bot_connect(bot)
            try:
                await UniMessage("ping").send(target=target)
            finally:
                adapter.bot_disconnect(bot)

            assert len(calls) == 1
            assert calls[0]["group_id"] == 1234567890
            assert str(calls[0]["message"]) == "ping"
        finally:
            await lifespan.__aexit__(None, None, None)

    asyncio.run(scenario())
