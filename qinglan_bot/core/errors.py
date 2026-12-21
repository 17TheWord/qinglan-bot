class BridgeError(Exception):
    """桥接领域错误基类。"""


class InvalidBindingError(BridgeError):
    """绑定参数不合法。"""


class AlreadyBoundError(BridgeError):
    """目标已经绑定到同一服务器。"""


class BindingNotFoundError(BridgeError):
    """目标尚未绑定到指定服务器。"""


class ServerNotConnectedError(BridgeError):
    """目标服务器当前未连接。"""


class DeliveryError(BridgeError):
    """单个目标的发送失败。"""
