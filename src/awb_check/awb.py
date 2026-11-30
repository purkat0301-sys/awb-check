"""IATA air waybill numbers: 3-digit prefix, 7-digit serial, modulus-7 check."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    raw: str
    compact: str
    ok: bool
    reason: str  # ok, empty, bad-length, bad-format, bad-check
    prefix: str = ""
    serial: str = ""
    check_digit: str = ""
    expected_check: str = ""

    def display(self) -> str:
        if self.compact and len(self.compact) == 11 and self.compact.isdigit():
            return f"{self.compact[:3]}-{self.compact[3:]}"
        return self.compact or self.raw


def compact(s: str) -> str:
    return re.sub(r"[\s\-]", "", s)


def check_digit_for(serial: str) -> str:
    """Unweighted modulus 7 of the 7-digit serial (IATA Resolution 600a)."""
    if not re.fullmatch(r"[0-9]{7}", serial):
        raise ValueError(f"serial must be 7 digits, got {serial!r}")
    return str(int(serial) % 7)


def make(prefix: str, serial: str) -> str:
    p = compact(prefix)
    s = compact(serial)
    if not re.fullmatch(r"[0-9]{3}", p):
        raise ValueError(f"prefix must be 3 digits, got {prefix!r}")
    if not re.fullmatch(r"[0-9]{7}", s):
        raise ValueError(f"serial must be 7 digits, got {serial!r}")
    return f"{p}-{s}{check_digit_for(s)}"


def check(s: str) -> Result:
    raw = s
    c = compact(s)
    if c == "":
        return Result(raw, c, False, "empty")
    if not c.isdigit():
        return Result(raw, c, False, "bad-format")
    if len(c) != 11:
        return Result(raw, c, False, "bad-length")
    prefix, serial, cd = c[:3], c[3:10], c[10]
    expected = check_digit_for(serial)
    if cd != expected:
        return Result(raw, c, False, "bad-check", prefix, serial, cd, expected)
    return Result(raw, c, True, "ok", prefix, serial, cd, expected)
