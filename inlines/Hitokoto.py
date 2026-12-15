import logging
import os
from typing import cast
from uuid import uuid4

import requests
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("YiYan Inline Plugin Loaded!")

def filter(arg: str):
    return arg == ""

def getYiYan():
    r = requests.get('https://v1.hitokoto.cn', timeout=5)
    r.raise_for_status()
    j = cast(dict[str, str], r.json())
    return {
        "md": escape_markdown(j["hitokoto"]) + "\n\t_--" + escape_markdown(j["from"]) + "_",
        "desc": j["hitokoto"],
    }


def run(_querybody: InlineQuery, _: object) -> InlineQueryResultArticle | None:
    try:
        yiyan = getYiYan()
    except (requests.RequestException, KeyError, ValueError):
        logger.exception("Hitokoto lookup failed")
        return None
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="一言", input_message_content=InputTextMessageContent(message_text=yiyan["md"], parse_mode='Markdown'), description=yiyan["desc"], thumbnail_url=os.getenv("BOTAVATAR"))
    return return_val
