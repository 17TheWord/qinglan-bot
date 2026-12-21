import argparse
from collections.abc import Sequence
import os


def _bootstrap_nonebot(*, register_adapters: bool = True) -> None:
    os.environ.setdefault("ENVIRONMENT", "prod")
    import nonebot

    nonebot.init()
    if register_adapters:
        from nonebot.adapters.minecraft import Adapter as MinecraftAdapter
        from nonebot.adapters.onebot.v11 import Adapter as OneBotAdapter
        from nonebot.adapters.qq import Adapter as QQAdapter

        driver = nonebot.get_driver()
        driver.register_adapter(MinecraftAdapter)
        driver.register_adapter(OneBotAdapter)
        driver.register_adapter(QQAdapter)
    if nonebot.load_plugin("qinglan_bot") is None:
        raise RuntimeError("插件 qinglan_bot 加载失败，已中止数据库操作")


def _database_command(command: str) -> None:
    _bootstrap_nonebot(register_adapters=False)
    from nonebot_plugin_orm.__main__ import main as orm_main

    orm_main([command], prog_name=f"qinglan-bot db {command}")


def db_upgrade() -> None:
    _database_command("upgrade")


def db_check() -> None:
    _database_command("check")


def run() -> None:
    _bootstrap_nonebot()
    import nonebot

    nonebot.run()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qinglan-bot",
        description="青岚 Bot 运维入口",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("run", help="启动 Bot")
    db_parser = subparsers.add_parser("db", help="数据库迁移")
    db_actions = db_parser.add_subparsers(dest="db_command", required=True)
    db_actions.add_parser("upgrade", help="升级到最新数据库结构")
    db_actions.add_parser("check", help="检查数据库结构一致性")
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "run":
        run()
    elif args.command == "db" and args.db_command == "upgrade":
        db_upgrade()
    elif args.command == "db" and args.db_command == "check":
        db_check()


if __name__ == "__main__":
    main()
