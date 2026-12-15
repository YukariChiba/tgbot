from utils.net import truncate_output, validate_host
from utils.telegramText import escape_html, escape_markdown


def test_escape_markdown():
    assert escape_markdown("a_b*c[d`\\") == "a\\_b\\*c\\[d\\`\\\\"
    assert escape_markdown(123) == "123"


def test_escape_html():
    assert escape_html("<b>&") == "&lt;b&gt;&amp;"


def test_validate_host():
    assert validate_host("1.1.1.1")
    assert validate_host("2001:db8::1")
    assert validate_host("example.com")
    assert validate_host("localhost")
    assert not validate_host("")
    assert not validate_host("-c")
    assert not validate_host("--help")
    assert not validate_host("example.com -c 1")
    assert not validate_host("a" * 64 + ".com")
    assert not validate_host("bad_host")


def test_truncate_output():
    assert truncate_output("short", 10) == "short"
    result = truncate_output("x" * 100, 30)
    assert len(result) == 30
    assert result.endswith("(truncated)")
