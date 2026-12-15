import asyncio
import logging
import os
import uuid

import emoji
from PIL import Image, ImageFont
from pilmoji import Pilmoji
from telegram import MessageOriginChannel, MessageOriginUser, Update
from telegram.constants import ChatAction
from telegram.ext import CommandHandler, ContextTypes

from utils.getProfilePhoto import getUserProfilePhoto
from utils.init import getEnvSafe
from utils.userInfo import getChannelName, getUserName
from utils.wrapTextImage import fitText, text_size

logger = logging.getLogger(__name__)

enabled = True

CENTER_POS = 820

TEXT_SIZE_EXLARGE = 56
TEXT_SIZE_LARGE = 48
TEXT_SIZE = 42
USER_SIZE = 28
CODE_SIZE = 20


def load():
    from utils.init import chk_dir
    chk_dir(getEnvSafe("CACHE_DIR") + "tmp/MakeQuote")
    global baseImage
    baseImage = Image.open(getEnvSafe("MODULE_MAKEQUOTE_BASEIMAGE"))
    logger.info("MakeQuote Plugin Loaded!")


def putText(base, text, pos, font_size, font_type, color=None):
    useFont = ImageFont.truetype(font_type, font_size)
    if text == "":
        _, h = text_size(base, "demo", useFont)
        return h
    w, h = text_size(base, text, useFont)
    base.text((pos[0] - w//2, pos[1]), text,
              fill=color,
              font=useFont, embedded_color=True,            emoji_scale_factor=0.8,
              emoji_position_offset=(0, font_size//2))
    return h


def putTexts(base, text_msg, text_user, text_userid):
    currentTextSize = TEXT_SIZE
    draw = Pilmoji(base)
    textFont = ImageFont.truetype(getEnvSafe("MODULE_MAKEQUOTE_TEXTFONT"), currentTextSize)
    texts = fitText(draw, textFont, text_msg, 640, 500)
    len_texts = len(texts.split('\n'))

    # Scaling, need recalc
    if(len_texts < 4):
        if(len_texts < 2):
            currentTextSize = TEXT_SIZE_EXLARGE
        else:
            currentTextSize = TEXT_SIZE_LARGE
        textFont = ImageFont.truetype(getEnvSafe("MODULE_MAKEQUOTE_TEXTFONT"), currentTextSize)
        texts = fitText(draw, textFont, text_msg, 640, 500)
        len_texts = len(texts.split('\n'))

    remaining_start = 270 - (currentTextSize * len_texts + 4) // 2
    for text in texts.split('\n'):
        remaining_start = remaining_start + putText(
            draw,
            text,
            (CENTER_POS, remaining_start),
            currentTextSize,
            os.getenv("MODULE_MAKEQUOTE_TEXTFONT")
        ) + 4

    remaining_start = remaining_start + currentTextSize // 2

    remaining_start = remaining_start + putText(
        draw,
        text_user,
        (CENTER_POS, remaining_start),
        USER_SIZE,
        os.getenv("MODULE_MAKEQUOTE_USERFONT")
    ) + 4

    remaining_start = remaining_start + USER_SIZE // 2

    remaining_start = remaining_start + putText(
        draw,
        text_userid,
        (CENTER_POS, remaining_start),
        CODE_SIZE,
        os.getenv("MODULE_MAKEQUOTE_CODEFONT"),
        color="gray"
    )


def makeQuoteGen(user: str, usertext: str, text: str):
    global baseImage
    uuid_file = uuid.uuid4()
    base = baseImage.copy()
    userPhoto = Image.open(
        getEnvSafe("CACHE_DIR") + "user_photo/" + user.lower()).resize((630, 630))
    userPhotoFull = Image.new('RGBA', base.size, color=0)
    userPhotoFull.paste(userPhoto, (-40, 0))
    base = Image.alpha_composite(userPhotoFull, base)
    putTexts(base, text, "— " + usertext, "@" + user)
    tmpfile = getEnvSafe("CACHE_DIR") + f"tmp/MakeQuote/{uuid_file}.png"
    base.save(tmpfile, "PNG")
    return tmpfile


async def makeQuote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reply_to = update.message.reply_to_message
    if not reply_to:
        await update.message.reply_text(
            emoji.emojize("*Generate quote image for replied message.*\nUsage: `/makequote`."), parse_mode='Markdown')
    elif not reply_to.text:
        await update.message.reply_text(
            emoji.emojize("`Error: No valid text.`"), parse_mode='Markdown')
    else:
        username = None
        username_text = None
        origin = reply_to.forward_origin
        if isinstance(origin, MessageOriginUser):
            username = origin.sender_user.username
            username_text = getUserName(origin.sender_user)
        elif isinstance(origin, MessageOriginChannel):
            username = origin.chat.username
            username_text = getChannelName(origin.chat)
        elif reply_to.from_user:
            username = reply_to.from_user.username
            username_text = getUserName(reply_to.from_user)
        if username is None or username_text is None:
            await update.message.reply_text("No username found.")
            return
        await context.bot.sendChatAction(
            chat_id=update.message.chat_id, action=ChatAction.UPLOAD_PHOTO)
        user = await getUserProfilePhoto(username)
        if user is None:
            await update.message.reply_text("No profile photo found.")
            return
        imgfile = None
        try:
            quotetext = reply_to.text
            if update.message.quote:
                quotetext = "...{}...".format(update.message.quote.text)
            imgfile = await asyncio.to_thread(
                makeQuoteGen, username, username_text, quotetext
            )
            with open(imgfile, 'rb') as image:
                await update.message.reply_photo(image)
        except Exception:
            logger.exception("Failed to generate quote image")
            await update.message.reply_text("Message too long or generation failed.")
            return
        finally:
            if imgfile and os.path.exists(imgfile):
                os.remove(imgfile)


handlers = [CommandHandler("makequote", makeQuote, block=False)]
