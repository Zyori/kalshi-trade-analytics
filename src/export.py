"""
Export raw session data from the Kalshi bot repo into this project's data/ directory.

Copies summary JSONs and produces flattened CSV files for notebook consumption.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from .loader import build_dataframes

BOT_SESSIONS = Path.home() / "github.com" / "Zyori" / "Kalshi-Bot" / "sessions"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def main() -> None:
    sessions_dest = DATA_DIR / "sessions"
    sessions_dest.mkdir(parents=True, exist_ok=True)

    copied = 0
    for f in sorted(BOT_SESSIONS.glob("*_summary.json")):
        shutil.copy2(f, sessions_dest / f.name)
        copied += 1
    print(f"Copied {copied} session files to {sessions_dest}")

    trades_df, abandoned_df, sessions_df = build_dataframes(sessions_dest)

    csv_dir = DATA_DIR
    trades_df.to_csv(csv_dir / "trades.csv", index=False)
    abandoned_df.to_csv(csv_dir / "abandoned.csv", index=False)
    sessions_df.to_csv(csv_dir / "sessions.csv", index=False)

    print(f"\nExported to {csv_dir}:")
    print(f"  trades.csv     — {len(trades_df)} rows")
    print(f"  abandoned.csv  — {len(abandoned_df)} rows")
    print(f"  sessions.csv   — {len(sessions_df)} rows")


if __name__ == "__main__":
    main()
