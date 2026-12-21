from nonebot_plugin_alconna import Target, UniMessage
from nonebot_plugin_alconna.uniseg.constraint import SupportAdapter, SupportScope

from ..core.errors import DeliveryError
from ..core.models import BridgeMessage, Endpoint


def endpoint_to_target(endpoint: Endpoint) -> Target:
    if endpoint.adapter == "onebot":
        if endpoint.scene != "group":
            raise DeliveryError(f"不支持的 OneBot 场景: {endpoint.scene}")
        return Target(
            id=endpoint.conversation_id,
            self_id=endpoint.bot_id,
            adapter=SupportAdapter.onebot11,
            platform="qq",
            scope=SupportScope.qq_client,
        )
    if endpoint.adapter == "qq":
        if endpoint.scene == "channel":
            return Target(
                id=endpoint.conversation_id,
                self_id=endpoint.bot_id,
                channel=True,
                adapter=SupportAdapter.qq,
                platform="qq",
                scope=SupportScope.qq_api,
            )
        if endpoint.scene == "group":
            return Target(
                id=endpoint.conversation_id,
                self_id=endpoint.bot_id,
                adapter=SupportAdapter.qq,
                platform="qq",
                scope=SupportScope.qq_client,
            )
        raise DeliveryError(f"不支持的 QQ 场景: {endpoint.scene}")
    raise DeliveryError(f"不支持的平台适配器: {endpoint.adapter}")


def format_platform_text(message: BridgeMessage, say_way: str) -> str:
    if message.sender_name:
        return f"{message.sender_name}{say_way}{message.text}"
    return message.text


class AlconnaPlatformGateway:
    """通过 Alconna Target/UniMessage 向已连接的平台 Bot 发送文本。"""

    def __init__(self, say_way: str = "：") -> None:
        self._say_way = say_way

    async def send(self, endpoint: Endpoint, message: BridgeMessage) -> None:
        target = endpoint_to_target(endpoint)
        await UniMessage(format_platform_text(message, self._say_way)).send(
            target=target
        )
