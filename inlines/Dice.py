import logging
import os
from typing import Any, cast
from uuid import uuid4

import dice
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

NOCACHE = True

def load():
    logger.info("Dice Inline Plugin Loaded!")


def filter(arg):
    try:
        d = cast(Any, dice.roll(arg))
        return d.random_element.amount < 20 and d.random_element.sides < 1000000
    except Exception:
        return False

def getDice(dice_text):
    elements = list(cast(Any, dice.roll(dice_text)))
    elements.sort()
    return "*投掷了骰子 [{}]*\n结果为:\n{}\n总和为: {}".format(
        escape_markdown(dice_text), str(elements), sum(elements))

def run(querybody: InlineQuery, _):
    result = getDice(querybody.query)
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="骰子: " + querybody.query, input_message_content=InputTextMessageContent(message_text=result, parse_mode='Markdown'), description="掷出一枚骰子。", thumbnail_url=os.getenv("MODULE_INLINE_DICE_AVATAR"))
    return return_val
