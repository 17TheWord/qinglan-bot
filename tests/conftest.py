import os
from pathlib import Path
import sys

import nonebot
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session", autouse=True)
def init_nonebot(tmp_path_factory):
    os.environ["ENVIRONMENT"] = "test"
    db_path = tmp_path_factory.mktemp("qinglan") / "qinglan.db"
    nonebot.init(
        driver="~fastapi+~httpx+~websockets",
        superusers={"999999999"},
        sqlalchemy_database_url=f"sqlite+aiosqlite:///{db_path}",
        alembic_startup_check=False,
    )
    return
