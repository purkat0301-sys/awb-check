> **Need to check a column of air waybill numbers before the shipment file goes to the airline or to customs? Start here.**
> awb-check confirms that an IATA AWB is eleven digits (a 3-digit prefix and an 8-digit serial including the check digit) and that the check digit is the unweighted modulus 7 of the serial. It does not look the number up at an airline.

<div align="center">

# awb-check

**Is this air waybill number well formed, and does the check digit agree?**

[![CI](https://github.com/purkat0301-sys/awb-check/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/awb-check/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/csv.svg" alt="awb-check csv reporting a bad check digit and a number that is too short" width="800">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A transposed digit in `232-12345676` still looks like an air waybill. The 11th digit is a check digit, so most of those typos can be caught locally before the file is sent on. A passing number is **not** proof that a carrier issued it.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/awb-check

awb-check code 232-12345675
awb-check make 232 1234567
awb-check csv shipments.csv
```

Accepted forms include `232-12345675`, `23212345675` and `232-1234 5675`. The CSV command looks for columns named `awb`, `awb_no`, `waybill`, `hawb` or `mawb`. Override with `--col`.

## What it checks

| Reason | Meaning |
|---|---|
| `bad-length` | Not exactly eleven digits after spaces and hyphens are removed |
| `bad-format` | A non-digit remains after spaces and hyphens are removed |
| `bad-check` | The last digit is not the remainder of the 7-digit serial divided by 7 (so it cannot be 7, 8 or 9) |

Exit codes: `0` all ok, `1` one or more bad numbers, `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/awb-check
- run: awb-check csv shipments.csv
```

## Limitations

- Airline prefixes are not looked up. Any three digits are accepted.
- House waybills that do not follow IATA Resolution 600a will fail the check digit.
- A correct check digit does not mean the number is unused, current, or assigned to this shipment.
- Tested on made-up tables and the public worked example, not on a live cargo system.

## Compared with other options

A GitHub search on 2026-12-01 found test-data repositories and online explanations of the modulus-7 rule, but no dedicated Python CSV checker under this name. Booking and customs systems validate against their own ledgers; awb-check is a local format check.

Related: [unlocode-check](https://github.com/purkat0301-sys/unlocode-check), [incoterm-check](https://github.com/purkat0301-sys/incoterm-check), [pack-csv](https://github.com/purkat0301-sys/pack-csv).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
