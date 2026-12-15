import logging
import re
from collections.abc import Callable
from typing import cast

from PIL.ImageFont import FreeTypeFont

logger = logging.getLogger(__name__)


def text_size(base: object, text: str, font: FreeTypeFont) -> tuple[int, int]:
    if hasattr(base, "textbbox"):
        textbbox = cast(
            Callable[..., tuple[int, int, int, int]],
            getattr(base, "textbbox"),  # noqa: B009
        )
        left, top, right, bottom = textbbox((0, 0), text, font=font)
        return right - left, bottom - top
    # Pilmoji exposes getsize instead of textbbox.
    getsize = cast(
        Callable[..., tuple[int, int]],
        getattr(base, "getsize"),  # noqa: B009
    )
    return getsize(text, font=font)


def _fits(base: object, text: str, font: FreeTypeFont, max_width: int) -> bool:
    width, _ = text_size(base, text, font)
    return width <= max_width


def fitText(
    base: object,
    font: FreeTypeFont,
    text: str,
    max_width: int,
    max_height: int,
    spacing: int = 4,
) -> str | None:
    words: list[str] = re.compile("[a-zA-Z0-9_]+|.").findall(text)
    line_height = font.size
    if line_height > max_height:
        return None

    lines: list[str] = []

    def add_line(line: str) -> bool:
        lines.append(line)
        if len(lines) * (line_height + spacing) > max_height:
            logger.debug("Text does not fit within max height")
            return False
        return True

    current = ""
    for word in words:
        if _fits(base, current + word, font, max_width):
            current += word
            continue

        if _fits(base, word, font, max_width):
            if current and not add_line(current):
                return None
            current = word
            continue

        # Single word is wider than max_width: split it across lines.
        if current and not add_line(current):
            return None
        current = ""
        remaining = word
        hyphenate = remaining.isascii() and remaining.isalpha()
        while remaining:
            low, high, best = 1, len(remaining), 0
            while low <= high:
                mid = (low + high) // 2
                suffix = "-" if hyphenate and mid < len(remaining) else ""
                if _fits(base, remaining[:mid] + suffix, font, max_width):
                    best = mid
                    low = mid + 1
                else:
                    high = mid - 1
            if best == 0:
                logger.debug("Single character exceeds max width")
                return None
            chunk = remaining[:best]
            remaining = remaining[best:]
            if remaining:
                if hyphenate:
                    chunk += "-"
                if not add_line(chunk):
                    return None
            else:
                current = chunk

    if current and not add_line(current):
        return None
    return "\n".join(lines)
