from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class EndpointRef:
    """平台聊天目标的稳定身份。"""

    adapter: str
    bot_id: str
    scene: str
    conversation_id: str
    display_name: str | None = None


@dataclass(frozen=True, slots=True)
class Endpoint:
    """已持久化的平台聊天目标。"""

    id: int
    adapter: str
    bot_id: str
    scene: str
    conversation_id: str
    display_name: str | None
    created_at: datetime
    updated_at: datetime

    def to_ref(self) -> EndpointRef:
        return EndpointRef(
            adapter=self.adapter,
            bot_id=self.bot_id,
            scene=self.scene,
            conversation_id=self.conversation_id,
            display_name=self.display_name,
        )


@dataclass(frozen=True, slots=True)
class Binding:
    id: int
    endpoint_id: int
    server_name: str
    enabled: bool


@dataclass(frozen=True, slots=True)
class MediaRef:
    kind: str
    url: str


@dataclass(frozen=True, slots=True)
class BridgeMessage:
    text: str
    sender_name: str = ""
    mentions: tuple[str, ...] = ()
    media: tuple[MediaRef, ...] = ()
    reply_author: str | None = None
    reply_text: str | None = None


@dataclass(frozen=True, slots=True)
class DeliveryResult:
    target: str
    success: bool
    error: str | None = None


@dataclass(frozen=True, slots=True)
class BindingStatus:
    server_name: str
    enabled: bool
    connected: bool
