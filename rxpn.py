"""Offline rupee expense tracker."""
import argparse
import csv
import os
import re
import sqlite3
from datetime import date
from pathlib import Path


def amount(text):
    if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,2})?", text):
        raise ValueError("Use a positive amount like 120.50 (up to 12 whole digits)")
    whole, _, fraction = text.partition(".")
    value = int(whole) * 100 + int(fraction.ljust(2, "0"))
    if not value:
        raise ValueError("Amount must exceed zero")
    return value


def money(paise):
    return f"{paise // 100}.{paise % 100:02d}"


def category(text):
    text = text.strip()
    if not text or not text[0].isalnum() or not text.isprintable():
        raise ValueError("Start the category with a letter or digit")
    return text


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="record an expense in rupees")
    add.add_argument("rupees", type=amount)
    add.add_argument("category", type=category)
    add.add_argument("--date", type=date.fromisoformat, default=date.today())
    for name in ("list", "summary", "export"):
        sub = commands.add_parser(name)
        sub.add_argument("--month", help="YYYY-MM, defaults to all months")
        if name == "export":
            sub.add_argument("file", type=Path)
    commands.add_parser("delete").add_argument("id", type=int)
    opts = parser.parse_args(args)
    month = getattr(opts, "month", None)
    if month is not None and not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month):
        parser.error("Use YYYY-MM")
    path = Path(os.getenv("RXPN_DB", Path.home() / ".rxpn.sqlite3"))
    try:
        db = sqlite3.connect(path)
        try:
            with db:
                db.execute("""CREATE TABLE IF NOT EXISTS expenses
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT,
                     category TEXT, paise INTEGER)""")
                if opts.command == "add":
                    cur = db.execute("INSERT INTO expenses(day, category, paise) VALUES(?,?,?)",
                                     (opts.date.isoformat(), opts.category, opts.rupees))
                    print(f"Added #{cur.lastrowid}  INR {money(opts.rupees)}")
                    return
                if opts.command == "delete":
                    if not db.execute("DELETE FROM expenses WHERE id=?", (opts.id,)).rowcount:
                        parser.error("Unknown expense ID")
                    print(f"Deleted #{opts.id}")
                    return
                rows = db.execute("""SELECT id, day, category, paise FROM expenses
                    WHERE day LIKE ? ORDER BY day, id""", ((month or "") + "%",))
                if opts.command == "export":
                    with opts.file.open("x", encoding="utf-8-sig", newline="") as out:
                        writer = csv.writer(out)
                        writer.writerow(["ID", "Date", "Category", "INR"])
                        for key, day, label, cost in rows:
                            writer.writerow([key, day, label, money(cost)])
                    print(f"Saved {opts.file}")
                    return
                totals = {}
                for key, day, label, cost in rows:
                    totals[label] = totals.get(label, 0) + cost
                    if opts.command == "list":
                        print(f"#{key}  {day}  {label}  INR {money(cost)}")
                if opts.command == "summary":
                    for label, cost in sorted(totals.items()):
                        print(f"{label}  INR {money(cost)}")
                print(f"Total  INR {money(sum(totals.values()))}")
        finally:
            db.close()
    except (OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
