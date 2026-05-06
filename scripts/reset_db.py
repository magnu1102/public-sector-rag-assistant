"""Local-only convenience: drop everything and re-run migrations.

Usage:
    python scripts/reset_db.py            # prompts for confirmation
    python scripts/reset_db.py --yes      # non-interactive

Refuses to run unless DATABASE_URL points at localhost or the docker `db` host.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from urllib.parse import urlparse

# Importable both from the repo root (../backend) and from inside the
# docker-compose backend container (/app). See scripts/ingest.py for context.
for candidate in (
    Path(__file__).resolve().parent.parent / "backend",
    Path("/app"),
):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from sqlalchemy import text  # noqa: E402

from app.config import settings  # noqa: E402
from app.db import engine  # noqa: E402

SAFE_HOSTS = {"localhost", "127.0.0.1", "db"}


def _assert_local() -> None:
    parsed = urlparse(settings.database_url.replace("+asyncpg", ""))
    host = parsed.hostname or ""
    if host not in SAFE_HOSTS:
        raise SystemExit(
            f"refusing to reset DB on non-local host {host!r}; "
            f"set DATABASE_URL to a local instance first."
        )


async def _reset() -> None:
    async with engine.begin() as conn:
        await conn.execute(text("DROP TABLE IF EXISTS chunks CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS documents CASCADE"))
        await conn.execute(text("DROP TABLE IF EXISTS alembic_version CASCADE"))
    await engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--yes", action="store_true", help="skip confirmation")
    args = parser.parse_args()

    _assert_local()
    if not args.yes:
        confirm = input(f"Drop all tables in {settings.database_url}? [y/N] ")
        if confirm.strip().lower() != "y":
            print("aborted.")
            return

    asyncio.run(_reset())
    print("dropped. now run: alembic -c backend/alembic.ini upgrade head")


if __name__ == "__main__":
    main()
