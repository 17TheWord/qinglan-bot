from ..core.errors import (
    BindingNotFoundError,
    InvalidBindingError,
    ServerNotConnectedError,
)
from ..core.models import BindingStatus, EndpointRef
from ..core.ports import RouteStore, ServerRegistry


class AdminService:
    """群聊命令和未来 WebUI 共用的绑定管理用例。"""

    def __init__(self, store: RouteStore, servers: ServerRegistry) -> None:
        self._store = store
        self._servers = servers

    async def bind(self, endpoint: EndpointRef, server_name: str) -> None:
        server_name = server_name.strip()
        if not server_name:
            raise InvalidBindingError("服务器名称不能为空")
        if not self._servers.is_connected(server_name):
            raise ServerNotConnectedError(f"服务器 {server_name} 当前未连接")
        await self._store.bind(endpoint, server_name)

    async def unbind(self, endpoint: EndpointRef, server_name: str) -> None:
        server_name = server_name.strip()
        if not server_name:
            raise InvalidBindingError("服务器名称不能为空")
        if not await self._store.unbind(endpoint, server_name):
            raise BindingNotFoundError(f"该聊天未绑定服务器 {server_name}")

    async def list_bindings(self, endpoint: EndpointRef) -> list[BindingStatus]:
        connected = set(self._servers.connected_servers())
        bindings = await self._store.list_bindings(endpoint)
        return [
            BindingStatus(
                server_name=binding.server_name,
                enabled=binding.enabled,
                connected=binding.server_name in connected,
            )
            for binding in bindings
        ]
