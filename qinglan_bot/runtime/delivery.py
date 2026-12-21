import asyncio
from collections.abc import Awaitable, Callable

from nonebot import logger

from ..core.models import DeliveryResult


class BoundedDeliveryExecutor:
    """按目标隔离故障并限制同时发送的任务数。"""

    def __init__(self, max_concurrency: int = 10) -> None:
        if max_concurrency < 1:
            raise ValueError("max_concurrency 必须大于 0")
        self._max_concurrency = max_concurrency

    async def run(
        self,
        tasks: list[tuple[str, Callable[[], Awaitable[None]]]],
    ) -> list[DeliveryResult]:
        if not tasks:
            return []

        results: list[DeliveryResult | None] = [None] * len(tasks)
        pending = iter(enumerate(tasks))

        async def worker() -> None:
            for index, (target, task) in pending:
                try:
                    await task()
                except Exception as exc:
                    logger.warning(f"[MC_QQ] 向 {target} 发送消息失败：{exc!r}")
                    results[index] = DeliveryResult(
                        target=target,
                        success=False,
                        error=str(exc) or type(exc).__name__,
                    )
                else:
                    results[index] = DeliveryResult(target=target, success=True)

        worker_count = min(self._max_concurrency, len(tasks))
        await asyncio.gather(*(worker() for _ in range(worker_count)))
        return [result for result in results if result is not None]
