import logging

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("ChatID Plugin Loaded!")


async def run(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    await update.message.reply_text(
        "*Chat ID:* " + str(update.message.chat.id), parse_mode='Markdown')


handlers = [CommandHandler("chatid", run, block=False)]
