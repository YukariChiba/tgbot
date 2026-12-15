from typing import cast

from PIL.ImageFont import FreeTypeFont

from utils.wrapTextImage import fitText, text_size


class FakeFont:
    size: int = 10
    char_width: int = 10


class FakeDraw:
    def textbbox(
        self, _xy: tuple[int, int], text: str, font: FakeFont | None = None
    ) -> tuple[int, int, int, int]:
        font = font or FakeFont()
        return (0, 0, len(text) * font.char_width, font.size)


class LegacyDraw:
    def getsize(self, text: str, font: FakeFont | None = None) -> tuple[int, int]:
        font = font or FakeFont()
        return len(text) * font.char_width, font.size


FAKE_FONT = FakeFont()
FONT: FreeTypeFont = cast(FreeTypeFont, cast(object, FAKE_FONT))


def test_text_size_prefers_textbbox():
    assert text_size(FakeDraw(), "abc", FONT) == (30, 10)


def test_text_size_supports_legacy_getsize():
    assert text_size(LegacyDraw(), "abc", FONT) == (30, 10)


def test_fit_text_keeps_short_text():
    assert fitText(FakeDraw(), FONT, "abc", 100, 100) == "abc"
    assert fitText(FakeDraw(), FONT, "", 100, 100) == ""


def test_fit_text_wraps_and_respects_width():
    result = fitText(FakeDraw(), FONT, "hello world", 60, 100)
    assert result is not None
    lines = result.splitlines()
    assert len(lines) == 2
    assert "".join(lines) == "hello world"
    assert all(len(line) * FAKE_FONT.char_width <= 60 for line in lines)


def test_fit_text_hyphenates_long_word():
    assert fitText(FakeDraw(), FONT, "abcdefghij", 50, 200) == "abcd-\nefgh-\nij"


def test_fit_text_returns_none_when_too_tall_or_narrow():
    assert fitText(FakeDraw(), FONT, "hello world", 60, 15) is None
    assert fitText(FakeDraw(), FONT, "x", 5, 100) is None
