import logging
import os
from collections.abc import Callable, Iterable
from typing import Protocol, cast
from uuid import uuid4

import dice
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

NOCACHE = True


class _DiceElement(Protocol):
    amount: int
    sides: int


class _DiceRoll(Protocol):
    random_element: _DiceElement


_roll = cast(Callable[[str], object], getattr(dice, "roll"))  # noqa: B009


def load():
    logger.info("Dice Inline Plugin Loaded!")


def filter(arg: str) -> bool:
    try:
        d = cast(_DiceRoll, _roll(arg))
        return d.random_element.amount < 20 and d.random_element.sides < 1000000
    except Exception:
        return False

def getDice(dice_text: str) -> str:
    elements = list(cast(Iterable[int], _roll(dice_text)))
    elements.sort()
    return "*投掷了骰子 [{}]*\n结果为:\n{}\n总和为: {}".format(
        escape_markdown(dice_text), str(elements), sum(elements))

def run(querybody: InlineQuery, _: object) -> InlineQueryResultArticle:
    result = getDice(querybody.query)
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="骰子: " + querybody.query, input_message_content=InputTextMessageContent(message_text=result, parse_mode='Markdown'), description="掷出一枚骰子。", thumbnail_url=os.getenv("MODULE_INLINE_DICE_AVATAR"))
    return return_val
