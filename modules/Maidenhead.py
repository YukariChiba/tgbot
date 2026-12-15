import asyncio
import logging
import os
import uuid

import emoji
import maidenhead as mh
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import CommandHandler, ContextTypes

from utils.init import getEnvSafe
from utils.mapRender import getImageCluster

logger = logging.getLogger(__name__)

enabled = True

step = [[1, 2, 8], [1/24, 2/24, 13], [1/240, 2/240, 16]]


def load():
    from utils.init import chk_dir
    chk_dir(getEnvSafe("CACHE_DIR") + "tmp/Maidenhead")
    logger.info("Maidenhead Plugin Loaded!")


def checkarg(arg: str):
    if len(arg) >= 4 and len(arg) <= 12 and not arg.isalnum():
        return False
    return True


def _render_map(loc: tuple[float, float], lat2: float, lon2: float, zoom: int, tmpfile: str):
    imagecluster = getImageCluster(loc[0], loc[1], lat2, lon2, zoom)
    imagecluster.save(tmpfile)


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args or len(context.args) != 1:
        await update.message.reply_text(emoji.emojize(
            ":globe_with_meridians: *Check the location of a maidenhead code.*\nUsage: `/maidenhead {CODE}`."), parse_mode='Markdown')
        return
    code = context.args[0].upper()
    if not checkarg(code):
        await update.message.reply_text(
            "`Error: Invalid argument.`", parse_mode='Markdown')
        return
    try:
        loc = mh.to_location(code)
    except ValueError:
        await update.message.reply_text(
            "`Error: Invalid argument.`", parse_mode='Markdown')
        return
    zonestep = step[0]
    if len(code) > 4:
        zonestep = step[1]
    if len(code) > 6:
        zonestep = step[2]
    await context.bot.sendChatAction(
        chat_id=update.message.chat_id, action=ChatAction.UPLOAD_PHOTO)
    returnText = "*Code*: `{0}`".format(code)
    cached = getEnvSafe("CACHE_DIR") + "tmp/Maidenhead/" + code + ".png"
    if not os.path.isfile(cached):
        tmpfile = getEnvSafe("CACHE_DIR") + f"tmp/Maidenhead/{uuid.uuid4().hex}.png"
        try:
            await asyncio.to_thread(
                _render_map,
                loc,
                loc[0] + zonestep[0] * 1.1,
                loc[1] + zonestep[1] * 1.1,
                int(zonestep[2]),
                tmpfile,
            )
            os.replace(tmpfile, cached)
        except Exception:
            logger.exception("Failed to render maidenhead map")
            await update.message.reply_text(
                "`Error: Failed to render map.`", parse_mode='Markdown')
            return
        finally:
            if os.path.exists(tmpfile):
                os.remove(tmpfile)
    with open(cached, "rb") as image:
        await update.message.reply_photo(
            image, caption=returnText, parse_mode='Markdown')


handlers = [CommandHandler("maidenhead", run, block=False)]
