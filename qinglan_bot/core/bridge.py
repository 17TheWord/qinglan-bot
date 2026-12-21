from collections.abc import Awaitable, Callable
from functools import partial

from .models import BridgeMessage, DeliveryResult, EndpointRef
from .ports import (
    DeliveryExecutor,
    MinecraftGateway,
    PlatformGateway,
    RouteStore,
)


class BridgeService:
    """负责双向消息路由和逐目标投递。"""

    def __init__(
        self,
        store: RouteStore,
        executor: DeliveryExecutor,
        minecraft: MinecraftGateway,
        platforms: dict[str, PlatformGateway],
    ) -> None:
        self._store = store
        self._executor = executor
        self._minecraft = minecraft
        self._platforms = platforms

    async def relay_from_platform(
        self, endpoint: EndpointRef, message: BridgeMessage
    ) -> list[DeliveryResult]:
        servers = await self._store.list_servers(endpoint)
        tasks: list[tuple[str, Callable[[], Awaitable[None]]]] = [
            (server, partial(self._send_to_minecraft, server, message))
            for server in servers
        ]
        return await self._executor.run(tasks)

    async def relay_from_minecraft(
        self, server_name: str, message: BridgeMessage
    ) -> list[DeliveryResult]:
        endpoints = await self._store.endpoints_for_server(server_name)
        tasks: list[tuple[str, Callable[[], Awaitable[None]]]] = []
        for endpoint in endpoints:
            gateway = self._platforms.get(endpoint.adapter)
            target_id = f"{endpoint.adapter}:{endpoint.conversation_id}"

            async def send(
                endpoint=endpoint, gateway=gateway, target_id=target_id
            ) -> None:
                if gateway is None:
                    raise RuntimeError(f"不支持的平台适配器: {endpoint.adapter}")
                await gateway.send(endpoint, message)

            tasks.append((target_id, send))
        return await self._executor.run(tasks)

    async def _send_to_minecraft(
        self, server_name: str, message: BridgeMessage
    ) -> None:
        await self._minecraft.send_message(server_name, message)
