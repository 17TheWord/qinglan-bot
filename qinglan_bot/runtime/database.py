from pathlib import Path
import sqlite3

from sqlalchemy import Engine, event
from sqlalchemy.engine import URL, make_url

_configured = False


def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
    module = type(dbapi_connection).__module__
    if "sqlite" not in module:
        return
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA journal_mode=WAL")
    finally:
        cursor.close()


def configure_database() -> None:
    """为进程内 SQLite 引擎启用外键、忙等待与 WAL。"""
    global _configured
    if _configured:
        return
    event.listen(Engine, "connect", _set_sqlite_pragmas)
    _configured = True


def reject_legacy_database(database_url: str | URL | None) -> None:
    """检测 0.1.x SQLite 数据库，拒绝静默改写。"""
    if not database_url or not isinstance(database_url, str | URL):
        return
    url = make_url(database_url)
    if url.get_backend_name() != "sqlite" or not url.database:
        return
    if url.database == ":memory:":
        return
    path = Path(url.database)
    if not path.is_file():
        return
    with sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
    if "tb_target_map" in tables:
        raise RuntimeError(
            "检测到 qinglan-bot 0.1.x 旧数据库（tb_target_map）。"
            "0.2.0 不迁移旧数据，请先备份并将旧数据库移走后再启动。"
        )
