"""Entrypoint CLI untuk TikTok Live Stream Key & OBS Auto-Sync."""

import sys

from src.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
