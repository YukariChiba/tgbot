from modules.RandomDress import _parse_user, formatMsg


def test_parse_user():
    assert _parse_user(["@alice"]) == "alice"
    assert _parse_user(["alice-01"]) == "alice-01"
    assert _parse_user(["@"]) is None
    assert _parse_user(["bad user"]) is None
    assert _parse_user(["a", "b"]) is None


def test_format_msg_escapes_markdown():
    assert formatMsg("a_b.png") == "Location: `a\\_b.png`"
