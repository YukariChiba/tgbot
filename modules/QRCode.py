import asyncio
import logging
import os
import uuid
from typing import Protocol, cast

from PIL import Image
from pyzbar.pyzbar import decode  # pyright: ignore[reportUnknownVariableType]
from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True


def load():
    from utils.init import chk_dir
    chk_dir(getEnvSafe("CACHE_DIR") + "tmp/QRCode")
    logger.info("QRCode Plugin Loaded!")


class _DecodedQRCode(Protocol):
    data: bytes


def _decode_qr(path: str) -> list[_DecodedQRCode]:
    with Image.open(path) as image:
        return cast(list[_DecodedQRCode], decode(image))


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    reply_message = update.message.reply_to_message
    if reply_message and len(context.args or []) == 0:
        target = None
        if reply_message.photo:
            target = reply_message.photo[-1]
        elif reply_message.sticker:
            target = reply_message.sticker
        if target:
            tmpfile = getEnvSafe("CACHE_DIR") + f"tmp/QRCode/{uuid.uuid4().hex}.png"
            try:
                telegram_file = await target.get_file()
                await telegram_file.download_to_drive(custom_path=tmpfile)
                result = await asyncio.to_thread(_decode_qr, tmpfile)
            except Exception:
                logger.exception("Failed to download or decode QR code")
                await update.message.reply_text(
                    "`Error: Failed to read image.`", parse_mode='Markdown')
                return
            finally:
                if os.path.exists(tmpfile):
                    os.remove(tmpfile)

            resultlist: list[str] = []
            for decd in result:
                resultlist.append("`{}`\n".format(
                    escape_markdown(decd.data.decode("utf-8", errors="replace"))))
            if len(resultlist) > 0:
                await update.message.reply_text(
                    "*Content*: \n{}".format("".join(resultlist)), parse_mode='Markdown')
            else:
                await update.message.reply_text(
                    "`Error: No QRCode found.`", parse_mode='Markdown')
        else:
            await update.message.reply_text(
                "`Error: No image found.`", parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*Scan a qrcode in replied message.*\nUsage: `/qrcode`.", parse_mode='Markdown')


handlers = [CommandHandler("qrcode", run, block=False)]
