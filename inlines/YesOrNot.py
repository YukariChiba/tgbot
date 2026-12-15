import logging
import os
import random
from uuid import uuid4

from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("YesOrNot Inline Plugin Loaded!")


def filter(arg: str):
    if arg == "":
        return False
    elif arg.endswith("?") or arg.endswith("？"):
        return True
    else:
        return False


def run(querybody: InlineQuery, _: object) -> InlineQueryResultArticle:
    if random.randint(1, 100) % 2 == 1:
        randVal = "准 / Yes"
    else:
        randVal = "不准 / No"
    retStr = '*问题：' + escape_markdown(querybody.query) + '*\n回答：' + randVal
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="准 (Yes) 还是 不准 (No)？", input_message_content=InputTextMessageContent(message_text=retStr, parse_mode='Markdown'), description=(querybody.query + " 的解答"), thumbnail_url=os.getenv("BOTAVATAR"))
    return return_val
