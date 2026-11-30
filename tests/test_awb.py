from awb_check.awb import check, check_digit_for, compact, make


def test_official_modulus_example():
    # Australian Border Force / IATA 600a worked example: serial 1234567, remainder 5.
    assert check_digit_for("1234567") == "5"
    assert check("232-12345675").ok
    assert check("23212345675").display() == "232-12345675"
    assert make("232", "1234567") == "232-12345675"


def test_spaced_forms():
    assert check("160-1234 5675").ok
    assert compact("160-1234 5675") == "16012345675"
    assert check("176-98765450").ok  # 9876545 % 7 == 0


def test_bad():
    assert check("").reason == "empty"
    assert check("160-1234567").reason == "bad-length"
    assert check("160-123456759").reason == "bad-length"
    assert check("16A-12345675").reason == "bad-format"
    assert check("160-12345676").reason == "bad-check"
    assert check("160-12345676").expected_check == "5"


def test_leading_zeros():
    assert make("020", "0000001") == "020-00000011"  # 1 % 7 == 1
    assert check("020-00000011").ok
    assert check("020-00000010").reason == "bad-check"


def test_roundtrip_many():
    for prefix in ("001", "020", "176", "232", "988"):
        for serial in ("0000000", "0000007", "0123456", "7654321", "9999999"):
            built = make(prefix, serial)
            r = check(built)
            assert r.ok, (built, r)
            assert r.prefix == prefix and r.serial == serial
