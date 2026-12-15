import logging
import random

from telegram import InputMediaPhoto, Update
from telegram.ext import CommandHandler, ContextTypes

logger = logging.getLogger(__name__)

enabled = True

def load():
    logger.info("FortuneTelling Plugin Loaded!")

async def run_senso(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    page = random.randint(1, 100)
    page_1 = InputMediaPhoto("https://raw.githubusercontent.com/fumiama/senso-ji-omikuji/main/{}_0.jpg".format(str(page)))
    page_2 = InputMediaPhoto("https://raw.githubusercontent.com/fumiama/senso-ji-omikuji/main/{}_1.jpg".format(str(page)))
    if context.args and len(context.args) != 0:
        await update.message.reply_text(
            "*Get a senso ji omikuji*\nUsage: `/senso`.", parse_mode='Markdown')
    else:
        await update.message.reply_media_group([page_1, page_2])

async def run_keifuk(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    page = random.randint(1, 100)
    page_1 = "https://taonet.siksikyuen.org.hk/images/StickEnquiry/stickPaper/{}.png".format(str(page))
    if context.args and len(context.args) != 0:
        await update.message.reply_text(
            "*Get a siksikyuen keifuk*\nUsage: `/siksikyuen`.", parse_mode='Markdown')
    else:
        await update.message.reply_photo(page_1, caption="https://taonet.siksikyuen.org.hk/StickEnquiry/{}/zh-TW".format(str(page)), parse_mode="Markdown")

handlers = [
    CommandHandler("senso", run_senso, block=False),
    CommandHandler("keifuk", run_keifuk, block=False)
]
