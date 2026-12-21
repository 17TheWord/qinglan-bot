from nonebot import get_plugin_config
from pydantic import BaseModel, Field, field_validator


class Config(BaseModel):
    """青岚 Bot 静态运行配置。动态绑定保存在数据库。"""

    say_way: str = "："
    """群聊消息中发送者名称与内容的间隔。"""
    guild_admin_roles: list[str] = Field(
        default_factory=lambda: ["频道主", "超级管理员"]
    )
    """QQ 频道允许管理绑定的身份组名称。"""
    max_concurrent_deliveries: int = 10
    """单个事件并发发送目标数的上限。"""

    @field_validator("max_concurrent_deliveries")
    @classmethod
    def validate_concurrency(cls, value: int) -> int:
        if not 1 <= value <= 50:
            raise ValueError("max_concurrent_deliveries 必须在 1 到 50 之间")
        return value


plugin_config = get_plugin_config(Config)
