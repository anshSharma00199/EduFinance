"""Compatibility entry point using the shared seed workflow."""
import asyncio
import os
import sys
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///edufinance_dev.db")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.seed_all import main

if __name__ == "__main__":
    asyncio.run(main())
