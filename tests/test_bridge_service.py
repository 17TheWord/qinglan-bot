import asyncio
from datetime import UTC, datetime


class FakeStore:
    def __init__(self) -> None:
        self.servers: dict[str, list[str]] = {}
        self.endpoints: dict[str, list] = {}

    async def bind(self, endpoint, server_name: str):
        raise NotImplementedError

    async def unbind(self, endpoint, server_name: str) -> bool:
        raise NotImplementedError

    async def list_bindings(self, endpoint):
        raise NotImplementedError

    async def list_servers(self, endpoint) -> list[str]:
        return self.servers.get(endpoint.conversation_id, [])

    async def endpoints_for_server(self, server_name: str) -> list:
        return self.endpoints.get(server_name, [])


class RecordingMinecraftGateway:
    def __init__(self, failing: set[str]) -> None:
        self.failing = failing
        self.calls: list[tuple[str, object]] = []

    async def send_message(self, server_name: str, message) -> None:
        self.calls.append((server_name, message))
        if server_name in self.failing:
            raise RuntimeError("minecraft unavailable")


class RecordingPlatformGateway:
    def __init__(self, failing: set[str]) -> None:
        self.failing = failing
        self.calls: list[tuple[object, object]] = []

    async def send(self, endpoint, message) -> None:
        self.calls.append((endpoint, message))
        if endpoint.conversation_id in self.failing:
            raise RuntimeError("platform unavailable")


def make_endpoint(conversation_id: str, adapter: str = "qq"):
    from qinglan_bot.core.models import Endpoint

    now = datetime.now(UTC)
    return Endpoint(
        id=1,
        adapter=adapter,
        bot_id="bot",
        scene="group",
        conversation_id=conversation_id,
        display_name=None,
        created_at=now,
        updated_at=now,
    )


async def test_bridge_isolates_failures_between_minecraft_servers():
    from qinglan_bot.core.bridge import BridgeService
    from qinglan_bot.core.models import BridgeMessage, EndpointRef
    from qinglan_bot.runtime.delivery import BoundedDeliveryExecutor

    store = FakeStore()
    ref = EndpointRef("onebot", "bot", "group", "source")
    store.servers["source"] = ["good", "bad", "slow"]
    minecraft = RecordingMinecraftGateway(failing={"bad"})
    bridge = BridgeService(
        store=store,  # type: ignore[arg-type]
        executor=BoundedDeliveryExecutor(max_concurrency=2),
        minecraft=minecraft,  # type: ignore[arg-type]
        platforms={},
    )
    message = BridgeMessage(text="hello", sender_name="Alice")

    results = await bridge.relay_from_platform(ref, message)

    assert [result.target for result in results] == ["good", "bad", "slow"]
    assert [result.success for result in results] == [True, False, True]
    assert len(minecraft.calls) == 3


async def test_bridge_isolates_failures_between_platform_targets():
    from qinglan_bot.core.bridge import BridgeService
    from qinglan_bot.core.models import BridgeMessage
    from qinglan_bot.runtime.delivery import BoundedDeliveryExecutor

    store = FakeStore()
    server = "Server"
    store.endpoints[server] = [
        make_endpoint("good"),
        make_endpoint("bad"),
        make_endpoint("other", adapter="onebot"),
    ]
    platform = RecordingPlatformGateway(failing={"bad"})
    bridge = BridgeService(
        store=store,  # type: ignore[arg-type]
        executor=BoundedDeliveryExecutor(max_concurrency=2),
        minecraft=RecordingMinecraftGateway(set()),  # type: ignore[arg-type]
        platforms={"qq": platform},  # type: ignore[dict-item]
    )
    message = BridgeMessage(text="hello")

    results = await bridge.relay_from_minecraft(server, message)

    by_target = {result.target: result for result in results}
    assert by_target["qq:good"].success is True
    assert by_target["qq:bad"].success is False
    assert by_target["onebot:other"].success is False
    assert "不支持的平台适配器" in (by_target["onebot:other"].error or "")
    assert len(platform.calls) == 2


async def test_delivery_executor_respects_concurrency_limit():
    from qinglan_bot.runtime.delivery import BoundedDeliveryExecutor

    executor = BoundedDeliveryExecutor(max_concurrency=2)
    active = 0
    max_active = 0

    async def task() -> None:
        nonlocal active, max_active
        active += 1
        max_active = max(max_active, active)
        await asyncio.sleep(0.01)
        active -= 1

    tasks = [(f"target-{index}", task) for index in range(6)]
    results = await executor.run(tasks)

    assert all(result.success for result in results)
    assert max_active == 2
