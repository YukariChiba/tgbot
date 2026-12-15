from modules.RandomDress import formatMsg, parse_user


def test_parse_user():
    assert parse_user(["@alice"]) == "alice"
    assert parse_user(["alice-01"]) == "alice-01"
    assert parse_user(["@"]) is None
    assert parse_user(["bad user"]) is None
    assert parse_user(["a", "b"]) is None


def test_format_msg_escapes_markdown():
    assert formatMsg("a_b.png") == "Location: `a\\_b.png`"
