import asyncio
import logging
from typing import Protocol, cast

from googletrans import Translator
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

translator = None


class _Translation(Protocol):
    src: str
    dest: str
    text: str


def load():
    global translator
    translator = Translator()
    logger.info("Translate Plugin Loaded!")


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    global translator
    if translator is None:
        return
    reply_message = update.message.reply_to_message
    if context.args and reply_message and len(context.args) <= 1:
        if reply_message.text:
            if len(reply_message.text) < 500:
                dest = "zh-CN"
                if len(context.args) == 1:
                    dest = context.args[0]
                try:
                    result = cast(
                        _Translation,
                        await asyncio.wait_for(
                            asyncio.to_thread(
                                translator.translate, reply_message.text, dest=dest
                            ),
                            timeout=15,
                        ),
                    )
                    await update.message.reply_text("Translate from `{0}` to `{1}`: \n\n{2}".format(
                        escape_markdown(result.src),
                        escape_markdown(result.dest),
                        escape_markdown(result.text)), parse_mode='Markdown')
                except ValueError:
                    await update.message.reply_text(
                        "`Error: Invalid language code.`", parse_mode='Markdown')
                except Exception:
                    logger.exception("Translation failed")
                    await update.message.reply_text(
                        "`Error: Translation failed.`", parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "`Error: Message too long.`", parse_mode='Markdown')
        else:
            await update.message.reply_text(
                "`Error: No text found.`", parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*Translate the replied message.*\nUsage: `/trans [lang_code]`.", parse_mode='Markdown')


handlers = [CommandHandler("trans", run, block=False), CommandHandler(
    "translate", run, block=False)]
