from dataclasses import dataclass

from ..admin.service import AdminService
from ..config import plugin_config
from ..core.bridge import BridgeService
from ..persistence.repositories import SqlAlchemyRouteStore
from ..platforms.alconna_adapter import AlconnaPlatformGateway
from ..platforms.minecraft import NoneBotMinecraftGateway
from .delivery import BoundedDeliveryExecutor
from .registry import NoneBotServerRegistry


@dataclass(slots=True)
class AppContainer:
    store: SqlAlchemyRouteStore
    registry: NoneBotServerRegistry
    minecraft: NoneBotMinecraftGateway
    bridge: BridgeService
    admin: AdminService


_container: AppContainer | None = None


def build_container(
    *,
    max_concurrency: int = 10,
    say_way: str = "：",
) -> AppContainer:
    store = SqlAlchemyRouteStore()
    registry = NoneBotServerRegistry()
    minecraft = NoneBotMinecraftGateway(say_way=say_way)
    platforms = {
        "onebot": AlconnaPlatformGateway(say_way),
        "qq": AlconnaPlatformGateway(say_way),
    }
    bridge = BridgeService(
        store=store,
        executor=BoundedDeliveryExecutor(max_concurrency),
        minecraft=minecraft,
        platforms=platforms,
    )
    admin = AdminService(store=store, servers=registry)
    return AppContainer(
        store=store,
        registry=registry,
        minecraft=minecraft,
        bridge=bridge,
        admin=admin,
    )


def get_container() -> AppContainer:
    global _container
    if _container is None:
        _container = build_container(
            max_concurrency=plugin_config.max_concurrent_deliveries,
            say_way=plugin_config.say_way,
        )
    return _container


def set_container(container: AppContainer | None) -> None:
    global _container
    _container = container
