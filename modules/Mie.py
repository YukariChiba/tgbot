import logging

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("Mie Plugin Loaded!")

async def run(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    await update.message.reply_text("咩～")


handlers = [CommandHandler("mie", run, block=False)]
