import os
from pathlib import Path
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def _cli_env(database_path: Path) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "ENVIRONMENT": "test",
            "DRIVER": "~fastapi+~httpx+~websockets",
            "SQLALCHEMY_DATABASE_URL": (f"sqlite+aiosqlite:///{database_path}"),
        }
    )
    return env


def test_cli_db_upgrade_and_check(tmp_path):
    database_path = tmp_path / "cli.db"
    env = _cli_env(database_path)

    upgrade = subprocess.run(
        [sys.executable, "-m", "qinglan_cli", "db", "upgrade"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert upgrade.returncode == 0, upgrade.stdout + upgrade.stderr

    check = subprocess.run(
        [sys.executable, "-m", "qinglan_cli", "db", "check"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert check.returncode == 0, check.stdout + check.stderr
    assert "没有检测到新的升级操作" in check.stdout

    with sqlite3.connect(database_path) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"alembic_version", "endpoints", "bindings"} <= tables
        endpoint_sql = conn.execute(
            "SELECT sql FROM sqlite_master WHERE name = 'endpoints'"
        ).fetchone()[0]
        binding_sql = conn.execute(
            "SELECT sql FROM sqlite_master WHERE name = 'bindings'"
        ).fetchone()[0]
        assert "uq_endpoints_identity" in endpoint_sql
        assert "uq_bindings_endpoint_server" in binding_sql
        assert "ON DELETE CASCADE" in binding_sql


def test_cli_db_upgrade_without_http_client_driver(tmp_path):
    database_path = tmp_path / "minimal-driver.db"
    env = _cli_env(database_path)
    env["DRIVER"] = "~fastapi"

    upgrade = subprocess.run(
        [sys.executable, "-m", "qinglan_cli", "db", "upgrade"],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert upgrade.returncode == 0, upgrade.stdout + upgrade.stderr


def test_cli_rejects_legacy_database_without_modifying_it(tmp_path):
    database_path = tmp_path / "legacy.db"
    with sqlite3.connect(database_path) as conn:
        conn.execute(
            "CREATE TABLE tb_target_map ("
            "id INTEGER PRIMARY KEY, server_name VARCHAR(100), target_data VARCHAR(255))"
        )
        conn.execute(
            "INSERT INTO tb_target_map (server_name, target_data) VALUES (?, ?)",
            ("OldServer", '{"legacy": true}'),
        )
        conn.commit()

    result = subprocess.run(
        [sys.executable, "-m", "qinglan_cli", "db", "upgrade"],
        cwd=ROOT,
        env=_cli_env(database_path),
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode != 0
    assert "0.1.x" in result.stdout + result.stderr
    with sqlite3.connect(database_path) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert tables == {"tb_target_map"}
        row = conn.execute(
            "SELECT server_name, target_data FROM tb_target_map"
        ).fetchone()
        assert row == ("OldServer", '{"legacy": true}')
