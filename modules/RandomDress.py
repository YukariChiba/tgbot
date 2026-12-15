import json
import logging
import os
import random
import re
from typing import cast

import emoji
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

dresslist: dict[str, list[str]] = {}

dresslist_lite: dict[str, list[str]] = {}

dressupstream = "https://github.com/Cute-Dress/Dress/blob/master"
dressupstream_lite = "https://github.com/KiritakeKumi/Dress-Lite/blob/master"

username_re = re.compile(r"@?[a-zA-Z0-9\-]+")


def formatMsg(photo: str) -> str:
    msg = "Location: `{}`".format(escape_markdown(photo))
    return msg


def load():
    global dresslist
    global dresslist_lite
    with open(getEnvSafe("MODULE_DRESS_DATA")) as f:
        dresslist = cast(dict[str, list[str]], json.load(f))
    with open(getEnvSafe("MODULE_DRESS_LITE_DATA")) as f:
        dresslist_lite = cast(dict[str, list[str]], json.load(f))
    if not os.path.exists(getEnvSafe("MODULE_DRESS_VOTE_DATA")):
        with open(getEnvSafe("MODULE_DRESS_VOTE_DATA"), "w") as f:
            json.dump({}, f)
    logger.info("RandomDress Plugin Loaded!")


def parse_user(args: list[str]) -> str | None:
    if len(args) != 1 or not username_re.fullmatch(args[0]):
        return None
    return args[0].lstrip("@")


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if context.args and len(context.args) >= 1:
        user = parse_user(context.args)
        if user is not None:
            if user in dresslist:
                dress = random.choice(dresslist[user])
                await update.message.reply_photo(
                    dressupstream + dress + "?raw=true", caption=formatMsg(dress), parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "`Error: Not found.`", parse_mode='Markdown')
        else:
            await update.message.reply_text(
                emoji.emojize(":dress: *Get a random dress photo from* `komeiji-satori/Dress`.\nUsage: `/dress [User ID]`."), parse_mode='Markdown')
    else:
        user = random.choice(list(dresslist.keys()))
        dress = random.choice(dresslist[user])
        await update.message.reply_photo(
            dressupstream + dress + "?raw=true", caption=formatMsg(dress), parse_mode='Markdown')


async def runlite(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if context.args and len(context.args) >= 1:
        user = parse_user(context.args)
        if user is not None:
            if user in dresslist_lite:
                dress = random.choice(dresslist_lite[user])
                await update.message.reply_photo(
                    dressupstream_lite + dress + "?raw=true", caption=formatMsg(dress), parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "`Error: Not found.`", parse_mode='Markdown')
        else:
            await update.message.reply_text(
                emoji.emojize(":dress: *Get a random dress photo from* `KiritakeKumi/Dress-Lite`.\nUsage: `/dresslite [User ID]`."), parse_mode='Markdown')
    else:
        user = random.choice(list(dresslist_lite.keys()))
        dress = random.choice(dresslist_lite[user])
        await update.message.reply_photo(
            dressupstream_lite + dress + "?raw=true", caption=formatMsg(dress), parse_mode='Markdown')


handlers = [CommandHandler("dress", run, block=False),
            CommandHandler("dresslite", runlite, block=False)]


def test():
    from dotenv import load_dotenv
    load_dotenv()
    load()
    print(random.choice(dresslist[random.choice(list(dresslist.keys()))]))


if __name__ == "__main__":
    test()
