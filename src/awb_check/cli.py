"""Command line for awb-check."""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

from . import __version__
from .awb import Result, check, compact, make


ALIASES = ("awb", "awb_no", "awb_number", "air_waybill", "waybill", "hawb", "mawb")


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        key = explicit.lower().replace(" ", "_")
        return lower.get(key) if explicit not in headers else explicit
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def _print_one(r: Result, fmt: str) -> None:
    if fmt == "json":
        json.dump(r.__dict__, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"{r.display()}: {'ok' if r.ok else r.reason}")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="awb-check",
        description="Check IATA air waybill numbers (prefix, serial, modulus-7 check digit).",
    )
    p.add_argument("--version", action="version", version=f"awb-check {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("code", help="check one AWB (020-12345675 or 02012345675)")
    t.add_argument("value")
    t.add_argument("--format", choices=("text", "json"), default="text")
    m = sub.add_parser("make", help="build an AWB from a 3-digit prefix and 7-digit serial")
    m.add_argument("prefix")
    m.add_argument("serial")
    s = sub.add_parser("csv", help="check a column of AWB numbers")
    s.add_argument("file")
    s.add_argument("--col", help="column name (default: awb, waybill, hawb, mawb)")
    s.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    if a.cmd == "make":
        try:
            print(make(a.prefix, a.serial))
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        return 0
    if a.cmd == "code":
        r = check(a.value)
        _print_one(r, a.format)
        return 0 if r.ok else 1
    path = Path(a.file)
    try:
        with _open(path) as fh:
            reader = csv.DictReader(fh)
            if not reader.fieldnames:
                raise ValueError(f"{path}: no header row")
            col = _col(list(reader.fieldnames), ALIASES, a.col)
            if col is None:
                raise ValueError(f"{path}: no AWB column (use --col)")
            rows: list[Result] = []
            locs: list[str] = []
            for n, rec in enumerate(reader, start=1):
                rows.append(check(rec.get(col) or ""))
                locs.append(f"row {n}")
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    bad = [r for r in rows if not r.ok]
    if a.format == "json":
        json.dump(
            {"rows": len(rows), "ok": len(rows) - len(bad), "errors": len(bad), "results": [r.__dict__ for r in rows]},
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
    else:
        print(f"{len(rows)} number(s): {len(rows) - len(bad)} ok, {len(bad)} error(s)")
        for loc, r in zip(locs, rows):
            if not r.ok:
                extra = f" (expected {r.expected_check})" if r.reason == "bad-check" else ""
                print(f"{loc}: {r.raw}: {r.reason}{extra}")
    return 1 if bad else 0
