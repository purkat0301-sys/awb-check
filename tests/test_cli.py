import json
from pathlib import Path
from awb_check.cli import main

EX = Path(__file__).resolve().parents[1] / "examples"


def test_code_ok(capsys):
    assert main(["code", "232-12345675"]) == 0
    assert "ok" in capsys.readouterr().out


def test_code_bad():
    assert main(["code", "232-12345676"]) == 1


def test_make(capsys):
    assert main(["make", "232", "1234567"]) == 0
    assert capsys.readouterr().out.strip() == "232-12345675"


def test_make_bad():
    assert main(["make", "22", "1234567"]) == 2


def test_csv_clean():
    assert main(["csv", str(EX / "awb-clean.csv")]) == 0


def test_csv_messy(capsys):
    assert main(["csv", str(EX / "awb.csv"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    reasons = {r["reason"] for r in data["results"] if not r["ok"]}
    assert "bad-check" in reasons
    assert "bad-length" in reasons


def test_missing():
    assert main(["csv", "/no/awb.csv"]) == 2
