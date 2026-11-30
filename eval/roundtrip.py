"""Generate many AWB numbers and confirm check() agrees with make()."""
from __future__ import annotations

from awb_check.awb import check, check_digit_for, make

SERIALS = [f"{n:07d}" for n in range(0, 10000, 37)] + ["0000000", "1234567", "9876543", "9999999"]
PREFIXES = ["001", "020", "160", "176", "232", "988"]


def main() -> int:
    n = 0
    for p in PREFIXES:
        for s in SERIALS:
            built = make(p, s)
            r = check(built)
            assert r.ok and r.expected_check == check_digit_for(s)
            # wrong check digit must fail
            wrong = str((int(r.check_digit) + 1) % 10)
            bad = check(f"{p}-{s}{wrong}")
            assert not bad.ok and bad.reason in {"bad-check", "bad-format"}
            n += 1
    print(f"{n} generated AWB numbers: make and check agree; a flipped check digit is rejected")
    print("worked example: serial 1234567 remainder 5 -> 232-12345675")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
