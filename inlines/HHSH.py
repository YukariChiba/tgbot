import logging
from collections.abc import Mapping
from typing import cast
from uuid import uuid4

import requests
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

def load():
    logger.info("HHSH Inline Plugin Loaded!")

def filter(arg: str):
    if arg == "":
        return False
    else:
        words = arg.split()
        if len(words) != 1:
            return False
        else:
            word = words[0]
            return word.isalnum()

def processResult(res: Mapping[str, object]) -> str:
    if "trans" in res:
        trans = cast(list[str], res["trans"])
        if trans == []:
            return ""
        hhshList = ', '.join(escape_markdown(x) for x in trans)
    elif "inputting" in res:
        inputting = cast(list[str], res["inputting"])
        if inputting == []:
            return ""
        hhshList = ', '.join(escape_markdown(x) for x in inputting)
    else:
        return ""
    return '*' + escape_markdown(cast(str, res["name"])) + ' 的意思：*\n' + hhshList + "\n"

def getWords(hhsh: str):
    return_value = ""
    r = requests.post(
        'https://lab.magiconch.com/api/nbnhhsh/guess', data={"text": hhsh}, timeout=5)
    r.raise_for_status()
    j = cast(list[Mapping[str, object]], r.json())
    if j == []:
        return ""
    for searchWord in j:
        return_value = return_value + processResult(searchWord)
    return return_value

def run(querybody: InlineQuery, _: object) -> InlineQueryResultArticle | None:
    try:
        hhsh = getWords(querybody.query)
    except (requests.RequestException, ValueError, KeyError):
        logger.exception("HHSH lookup failed")
        return None
    if hhsh == "":
        return None
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="好好说话", input_message_content=InputTextMessageContent(message_text=hhsh, parse_mode='Markdown'), description=(querybody.query + "的意思"), thumbnail_url=getEnvSafe("BOTAVATAR"))
    return return_val
