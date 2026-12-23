from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_DB = Path("privacyledger.db")


def connect(path: Path) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def initialize(db: sqlite3.Connection) -> None:
    db.execute("""
        CREATE TABLE IF NOT EXISTS systems (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL COLLATE NOCASE UNIQUE,
            owner TEXT NOT NULL,
            retention_days INTEGER NOT NULL CHECK (retention_days BETWEEN 1 AND 36500),
            created_at TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY,
            system_id INTEGER NOT NULL REFERENCES systems(id) ON DELETE CASCADE,
            reviewed_at TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        )
    """)
    db.commit()


def add_system(db: sqlite3.Connection, name: str, owner: str, days: int) -> None:
    name, owner = name.strip(), owner.strip()
    if not name or not owner:
        raise ValueError("name and owner are required")
    if not 1 <= days <= 36500:
        raise ValueError("retention-days must be between 1 and 36500")
    db.execute(
        "INSERT INTO systems(name, owner, retention_days, created_at) VALUES (?, ?, ?, ?)",
        (name, owner, days, datetime.now(timezone.utc).isoformat()),
    )
    db.commit()


def report(db: sqlite3.Connection, output: Path | None) -> None:
    today = datetime.now(timezone.utc).date()
    rows = db.execute("""
        SELECT s.name, s.owner, s.retention_days, s.created_at,
               max(r.reviewed_at) AS last_review
        FROM systems s LEFT JOIN reviews r ON r.system_id = s.id
        GROUP BY s.id ORDER BY s.name COLLATE NOCASE
    """)
    destination = output.open("w", newline="", encoding="utf-8") if output else None
    try:
        writer = csv.writer(destination if destination else sys.stdout)
        writer.writerow(["system", "owner", "retention_days", "review_due", "last_review"])
        for row in rows:
            anchor = row["last_review"] or row["created_at"]
            due = datetime.fromisoformat(anchor).date() + timedelta(days=row["retention_days"])
            writer.writerow([row["name"], row["owner"], row["retention_days"], due.isoformat(), row["last_review"] or ""])
    finally:
        if destination:
            destination.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="privacyledger")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create the local register")
    add = commands.add_parser("add-system", help="add a system to the register")
    add.add_argument("--name", required=True)
    add.add_argument("--owner", required=True)
    add.add_argument("--retention-days", type=int, required=True)
    export = commands.add_parser("report", help="write an advisory retention report")
    export.add_argument("--output", type=Path)

    args = parser.parse_args()
    try:
        with connect(args.db) as db:
            initialize(db)
            if args.command == "add-system":
                add_system(db, args.name, args.owner, args.retention_days)
            elif args.command == "report":
                report(db, args.output)
    except (sqlite3.Error, OSError, ValueError) as exc:
        parser.exit(2, f"privacyledger: {exc}\n")


if __name__ == "__main__":
    main()
