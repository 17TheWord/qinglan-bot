import os
from pathlib import Path
import shutil
import sys
import tempfile

from nonebug import NONEBOT_INIT_KWARGS
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

_TEST_DB_DIR: Path | None = None


def pytest_configure(config: pytest.Config) -> None:
    global _TEST_DB_DIR
    os.environ["ENVIRONMENT"] = "test"
    _TEST_DB_DIR = Path(tempfile.mkdtemp(prefix="qinglan-bot-test-"))
    database_url = os.environ.get(
        "TEST_DATABASE_URL",
        f"sqlite+aiosqlite:///{_TEST_DB_DIR / 'qinglan.db'}",
    )
    config.stash[NONEBOT_INIT_KWARGS] = {
        "driver": "~fastapi+~httpx+~websockets",
        "superusers": {"999999999"},
        "sqlalchemy_database_url": database_url,
        "alembic_startup_check": False,
    }


def pytest_unconfigure(config: pytest.Config) -> None:
    if _TEST_DB_DIR is not None:
        shutil.rmtree(_TEST_DB_DIR, ignore_errors=True)


@pytest.fixture(scope="session", autouse=True)
async def after_nonebot_init(after_nonebot_init: None):
    import nonebot
    from nonebot.adapters.minecraft import Adapter as MinecraftAdapter
    from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
    from nonebot.adapters.qq import Adapter as QQAdapter

    driver = nonebot.get_driver()
    driver.register_adapter(MinecraftAdapter)
    driver.register_adapter(OneBotAdapter)
    driver.register_adapter(QQAdapter)
    nonebot.load_from_toml("pyproject.toml")


@pytest.fixture(autouse=True)
async def reset_container():
    from qinglan_bot.runtime.container import set_container

    set_container(None)
    yield
    set_container(None)
