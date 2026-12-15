import json
import logging
import os
import random
from uuid import uuid4

from telegram import InlineQueryResultArticle, InputTextMessageContent

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

contentList = []

def load():
    global contentList
    with open(getEnvSafe("MODULE_INLINE_DJT_JSON")) as f:
        contentList = json.load(f)
    logger.info("DJT Inline Plugin Loaded!")

def filter(arg: str):
    return arg == ""

def getDJT():
    return random.choice(contentList)["content"]

def run(querybody, _):
    djt = getDJT()
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="毒鸡汤", input_message_content=InputTextMessageContent(message_text=escape_markdown(djt), parse_mode='Markdown'), description=djt, thumbnail_url=os.getenv("BOTAVATAR"))
    return return_val
