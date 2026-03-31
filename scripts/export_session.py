#!/usr/bin/env python3
"""
scripts/export_session.py  –  Export a ForgeAI session's files to disk

Calls the ForgeAI API, fetches a completed session by ID, and writes
all generated files into a local output directory.

Usage:
    python scripts/export_session.py <session_id> [--out ./output] [--api http://localhost:8000]

Requirements:
    pip install httpx

Author: Hassan Saleem (github.com/hassansaleem-aptly)
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export a ForgeAI session's generated files to disk."
    )
    parser.add_argument("session_id", help="ForgeAI session UUID")
    parser.add_argument(
        "--out",
        default="./output",
        help="Output directory (default: ./output)",
    )
    parser.add_argument(
        "--api",
        default="http://localhost:8000",
        help="ForgeAI API base URL (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--poll",
        action="store_true",
        help="Poll until the session is done (for in-progress jobs)",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=5,
        help="Polling interval in seconds (default: 5)",
    )
    args = parser.parse_args()

    try:
        import httpx
    except ImportError:
        print("ERROR: httpx is required. Install it with: pip install httpx")
        sys.exit(1)

    api_url    = args.api.rstrip("/")
    session_url = f"{api_url}/sessions/{args.session_id}"

    print(f"⚡ ForgeAI Session Export")
    print(f"   Session ID : {args.session_id}")
    print(f"   API        : {api_url}")
    print(f"   Output     : {args.out}")
    print()

    with httpx.Client(timeout=30) as client:
        while True:
            response = client.get(session_url)

            if response.status_code == 404:
                print(f"ERROR: Session '{args.session_id}' not found.")
                sys.exit(1)

            response.raise_for_status()
            session = response.json()
            status  = session["status"]

            print(f"Status: {status}")

            if status == "done":
                break
            elif status == "failed":
                print(f"ERROR: Session failed — {session.get('error', 'unknown error')}")
                sys.exit(1)
            elif args.poll:
                print(f"Waiting {args.poll_interval}s...")
                time.sleep(args.poll_interval)
            else:
                print("Session is not done yet. Use --poll to wait.")
                sys.exit(0)

    # Write files to disk
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = session.get("files", [])
    if not files:
        print("No files in session.")
        sys.exit(0)

    for file_obj in files:
        filename = file_obj["filename"]
        content  = file_obj.get("content", "")
        language = file_obj.get("language", "text")
        out_path = out_dir / filename
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print(f"  ✓  {filename}  [{language}]  ({out_path})")

    token_stats = session.get("token_stats")
    if token_stats:
        print()
        print(f"  Tokens used : {token_stats.get('total_tokens', 'N/A'):,}")
        cost = token_stats.get("estimated_cost_usd", 0)
        if cost:
            print(f"  Est. cost   : ${cost:.5f}")

    print(f"\n✅ {len(files)} file(s) exported to: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
