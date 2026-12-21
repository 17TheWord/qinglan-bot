import pytest

from tests.helpers import unique_name


class FakeServerRegistry:
    def __init__(self, servers: set[str]) -> None:
        self.servers = servers

    def connected_servers(self) -> list[str]:
        return sorted(self.servers)

    def is_connected(self, server_name: str) -> bool:
        return server_name in self.servers


def make_ref(conversation_id: str | None = None):
    from qinglan_bot.core.models import EndpointRef

    return EndpointRef(
        adapter="onebot",
        bot_id="123456789",
        scene="group",
        conversation_id=conversation_id or unique_name("conversation"),
    )


async def test_route_store_bind_unbind_and_unique_constraints():
    from qinglan_bot.core.errors import AlreadyBoundError
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    store = SqlAlchemyRouteStore()
    ref = make_ref()
    other_ref = make_ref()
    server = unique_name("Server")

    binding = await store.bind(ref, server)
    assert binding.server_name == server
    assert await store.list_servers(ref) == [server]

    with pytest.raises(AlreadyBoundError):
        await store.bind(ref, server)

    await store.bind(other_ref, server)
    endpoints = await store.endpoints_for_server(server)
    assert {endpoint.conversation_id for endpoint in endpoints} == {
        ref.conversation_id,
        other_ref.conversation_id,
    }

    assert await store.unbind(ref, server) is True
    assert await store.unbind(ref, server) is False
    assert await store.list_servers(ref) == []
    assert await store.list_servers(other_ref) == [server]


async def test_deleting_endpoint_cascades_to_bindings():
    from nonebot_plugin_orm import get_session
    from sqlalchemy import select

    from qinglan_bot.persistence.models import EndpointModel
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    store = SqlAlchemyRouteStore()
    ref = make_ref()
    server = unique_name("Server")
    await store.bind(ref, server)

    async with get_session() as session:
        endpoint = (
            await session.execute(
                select(EndpointModel).where(
                    EndpointModel.conversation_id == ref.conversation_id
                )
            )
        ).scalar_one()
        await session.delete(endpoint)
        await session.commit()

    assert await store.list_servers(ref) == []
    assert await store.endpoints_for_server(server) == []


async def test_admin_service_validates_permissions_and_status():
    from qinglan_bot.admin.service import AdminService
    from qinglan_bot.core.errors import (
        BindingNotFoundError,
        InvalidBindingError,
        ServerNotConnectedError,
    )
    from qinglan_bot.persistence.repositories import SqlAlchemyRouteStore

    store = SqlAlchemyRouteStore()
    ref = make_ref()
    server = unique_name("Server")
    registry = FakeServerRegistry({server})
    admin = AdminService(store=store, servers=registry)

    with pytest.raises(InvalidBindingError):
        await admin.bind(ref, "   ")

    missing_server = unique_name("Missing")
    with pytest.raises(ServerNotConnectedError):
        await admin.bind(ref, missing_server)

    await admin.bind(ref, server)
    bindings = await admin.list_bindings(ref)
    assert len(bindings) == 1
    assert bindings[0].connected is True

    registry.servers.clear()
    bindings = await admin.list_bindings(ref)
    assert bindings[0].connected is False

    with pytest.raises(BindingNotFoundError):
        await admin.unbind(ref, unique_name("Unknown"))

    await admin.unbind(ref, server)
    assert await admin.list_bindings(ref) == []
