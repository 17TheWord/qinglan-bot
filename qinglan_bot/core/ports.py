from collections.abc import Awaitable, Callable
from typing import Protocol

from .models import Binding, BridgeMessage, DeliveryResult, Endpoint, EndpointRef


class ServerRegistry(Protocol):
    def connected_servers(self) -> list[str]: ...

    def is_connected(self, server_name: str) -> bool: ...


class RouteStore(Protocol):
    async def bind(self, endpoint: EndpointRef, server_name: str) -> Binding: ...

    async def unbind(self, endpoint: EndpointRef, server_name: str) -> bool: ...

    async def list_bindings(self, endpoint: EndpointRef) -> list[Binding]: ...

    async def list_servers(self, endpoint: EndpointRef) -> list[str]: ...

    async def endpoints_for_server(self, server_name: str) -> list[Endpoint]: ...


class PlatformGateway(Protocol):
    async def send(self, endpoint: Endpoint, message: BridgeMessage) -> None: ...


class MinecraftGateway(Protocol):
    async def send_message(self, server_name: str, message: BridgeMessage) -> None: ...


class DeliveryExecutor(Protocol):
    async def run(
        self,
        tasks: list[tuple[str, Callable[[], Awaitable[None]]]],
    ) -> list[DeliveryResult]: ...
