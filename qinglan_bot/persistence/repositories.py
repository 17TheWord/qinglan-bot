from nonebot_plugin_orm import get_session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..core.errors import AlreadyBoundError
from ..core.models import Binding, Endpoint, EndpointRef
from .models import BindingModel, EndpointModel


def _to_endpoint(model: EndpointModel) -> Endpoint:
    return Endpoint(
        id=model.id,
        adapter=model.adapter,
        bot_id=model.bot_id,
        scene=model.scene,
        conversation_id=model.conversation_id,
        display_name=model.display_name,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _to_binding(model: BindingModel) -> Binding:
    return Binding(
        id=model.id,
        endpoint_id=model.endpoint_id,
        server_name=model.server_name,
        enabled=model.enabled,
    )


def _endpoint_filters(ref: EndpointRef):
    return (
        EndpointModel.adapter == ref.adapter,
        EndpointModel.bot_id == ref.bot_id,
        EndpointModel.scene == ref.scene,
        EndpointModel.conversation_id == ref.conversation_id,
    )


class SqlAlchemyRouteStore:
    """基于官方 nonebot-plugin-orm 的持久化路由仓储。"""

    async def bind(self, endpoint: EndpointRef, server_name: str) -> Binding:
        last_error: IntegrityError | None = None
        for _ in range(2):
            try:
                async with get_session() as session:
                    async with session.begin():
                        endpoint_model = (
                            await session.execute(
                                select(EndpointModel).where(
                                    *_endpoint_filters(endpoint)
                                )
                            )
                        ).scalar_one_or_none()
                        if endpoint_model is None:
                            endpoint_model = EndpointModel(
                                adapter=endpoint.adapter,
                                bot_id=endpoint.bot_id,
                                scene=endpoint.scene,
                                conversation_id=endpoint.conversation_id,
                                display_name=endpoint.display_name,
                            )
                            session.add(endpoint_model)
                            await session.flush()

                        existing = (
                            await session.execute(
                                select(BindingModel).where(
                                    BindingModel.endpoint_id == endpoint_model.id,
                                    BindingModel.server_name == server_name,
                                )
                            )
                        ).scalar_one_or_none()
                        if existing is not None:
                            raise AlreadyBoundError(f"该聊天已绑定服务器 {server_name}")

                        binding_model = BindingModel(
                            endpoint_id=endpoint_model.id,
                            server_name=server_name,
                        )
                        session.add(binding_model)
                        await session.flush()
                        return _to_binding(binding_model)
            except IntegrityError as exc:
                last_error = exc
        raise AlreadyBoundError(
            f"绑定服务器 {server_name} 时发生并发冲突，请重试"
        ) from last_error

    async def unbind(self, endpoint: EndpointRef, server_name: str) -> bool:
        async with get_session() as session:
            async with session.begin():
                endpoint_model = (
                    await session.execute(
                        select(EndpointModel).where(*_endpoint_filters(endpoint))
                    )
                ).scalar_one_or_none()
                if endpoint_model is None:
                    return False

                binding_model = (
                    await session.execute(
                        select(BindingModel).where(
                            BindingModel.endpoint_id == endpoint_model.id,
                            BindingModel.server_name == server_name,
                        )
                    )
                ).scalar_one_or_none()
                if binding_model is None:
                    return False

                await session.delete(binding_model)
                return True

    async def list_bindings(self, endpoint: EndpointRef) -> list[Binding]:
        async with get_session() as session:
            rows = (
                await session.execute(
                    select(BindingModel)
                    .join(
                        EndpointModel,
                        BindingModel.endpoint_id == EndpointModel.id,
                    )
                    .where(*_endpoint_filters(endpoint))
                    .order_by(BindingModel.server_name)
                )
            ).scalars()
            return [_to_binding(row) for row in rows]

    async def list_servers(self, endpoint: EndpointRef) -> list[str]:
        async with get_session() as session:
            rows = (
                await session.execute(
                    select(BindingModel.server_name)
                    .join(
                        EndpointModel,
                        BindingModel.endpoint_id == EndpointModel.id,
                    )
                    .where(
                        *_endpoint_filters(endpoint),
                        BindingModel.enabled.is_(True),
                    )
                    .order_by(BindingModel.server_name)
                )
            ).scalars()
            return list(rows)

    async def endpoints_for_server(self, server_name: str) -> list[Endpoint]:
        async with get_session() as session:
            rows = (
                await session.execute(
                    select(EndpointModel)
                    .join(
                        BindingModel,
                        BindingModel.endpoint_id == EndpointModel.id,
                    )
                    .where(
                        BindingModel.server_name == server_name,
                        BindingModel.enabled.is_(True),
                    )
                    .order_by(EndpointModel.id)
                )
            ).scalars()
            return [_to_endpoint(row) for row in rows]
