"""CLI: ingest a directory (or single file) of Markdown or PDF documents.

Usage (from inside the backend container or a venv with backend deps):
    python scripts/ingest.py data/sample
    python scripts/ingest.py data/raw/some-file.md
    python scripts/ingest.py data/raw/some-file.pdf
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

# Make the backend `app` package importable in two contexts:
#   1. Native run from repo root: `python scripts/ingest.py data/sample`
#      -> add ../backend relative to this file.
#   2. Inside the docker-compose backend container, where /app is the
#      backend root and PYTHONPATH already includes it. Both paths are
#      added defensively; whichever exists first wins.
for candidate in (
    Path(__file__).resolve().parent.parent / "backend",
    Path("/app"),
):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from app.ingestion.pipeline import ingest_dir  # noqa: E402


async def _main(target: Path) -> int:
    if not target.exists():
        print(f"error: {target} does not exist", file=sys.stderr)
        return 2
    stats = await ingest_dir(target)
    print(
        f"Done. documents_processed={stats.documents_processed} "
        f"documents_skipped={stats.documents_skipped} "
        f"chunks_created={stats.chunks_created} "
        f"chunks_skipped_existing={stats.chunks_skipped_existing}"
    )
    return 0


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-5s %(name)s | %(message)s",
    )
    parser = argparse.ArgumentParser(description="Ingest Markdown/PDF documents into the RAG index.")
    parser.add_argument("path", type=Path, help="Directory, .md file, or .pdf file")
    args = parser.parse_args()
    sys.exit(asyncio.run(_main(args.path)))


if __name__ == "__main__":
    main()
