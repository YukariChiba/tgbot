import asyncio
import logging
import os
import re
import uuid

import emoji
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import CommandHandler, ContextTypes

from utils.getProfilePhoto import getUserProfilePhoto
from utils.init import getEnvSafe

logger = logging.getLogger(__name__)

username_pattern = re.compile("[A-Za-z0-9_]+")

baseImage = None
baseBreedImage = None

enabled = True


def load():
    from utils.init import chk_dir
    chk_dir(getEnvSafe("CACHE_DIR") + "tmp/Love")
    global baseImage, baseBreedImage
    baseBreedImage = Image.open(getEnvSafe("MODULE_LOVE_BREEDBASEIMAGE"))
    baseImage = Image.open(getEnvSafe("MODULE_LOVE_BASEIMAGE"))
    logger.info("Love Plugin Loaded!")

def validUsername(arg: str):
    return arg.startswith("@") and username_pattern.fullmatch(arg[1:]) and len(arg) > 4 and len(arg) < 17

def validArg(args: list[str]):
    if len(args) == 1 and validUsername(args[0]):
        return True
    elif len(args) == 2 and validUsername(args[0]) and validUsername(args[1]):
        return True
    else:
        return False


def putRoundPhoto(base: Image.Image, user: Image.Image, pos: tuple[int, int]):
    w, _ = user.size
    alpha_layer = Image.new('L', (w, w), 0)
    draw = ImageDraw.Draw(alpha_layer)
    draw.ellipse((0, 0, w, w), fill=255)
    base.paste(user, pos, alpha_layer)

def putText(base: Image.Image, text: str, pos: tuple[int, int]):
    font = ImageFont.truetype(getEnvSafe("MODULE_LOVE_TEXTFONT"), 36)
    draw = ImageDraw.Draw(base)
    w = draw.textlength(text, font=font)
    draw.text((pos[0]-w/2, pos[1]), text, font=font,
              stroke_fill="black", stroke_width=4)

def makeLove(user1: str, user2: str, imageType: int, tmpfile: str):
    global baseImage, baseBreedImage
    assert baseImage is not None and baseBreedImage is not None
    if imageType == 1:
        base = baseBreedImage.copy()
    else:
        base = baseImage.copy()
    with Image.open(getEnvSafe("CACHE_DIR") + "user_photo/" + user1.lower()) as photo1:
        user1Photo = photo1.resize((200, 200))
    with Image.open(getEnvSafe("CACHE_DIR") + "user_photo/" + user2.lower()) as photo2:
        user2Photo = photo2.resize((200, 200))
    putRoundPhoto(base, user1Photo, (140, 150))
    putRoundPhoto(base, user2Photo, (660, 150))
    putText(base, "@" + user1, (240, 380))
    putText(base, "@" + user2, (760, 380))
    base.save(tmpfile, "WEBP")


async def love(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await gen(update, context, 0)


async def breed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await gen(update, context, 1)


async def gen(update: Update, context: ContextTypes.DEFAULT_TYPE, imageType: int) -> None:
    if update.message is None:
        return
    if not context.args or not validArg(context.args):
        await update.message.reply_text(
            emoji.emojize(":heart_with_arrow: *跟某人/让两人贴贴.*\nUsage: `/love {@someone} [@anotherone]`.\n_Alias:_ `/tie`"), parse_mode='Markdown')
    else:
        await context.bot.sendChatAction(
            chat_id=update.message.chat_id, action=ChatAction.UPLOAD_PHOTO)
        if len(context.args) == 1:
            from_user = update.message.from_user
            if from_user is None or not from_user.username:
                await update.message.reply_text("坏掉了，可能是没照片。")
                return
            user1id = from_user.username
            user2id = context.args[0][1:]
        else:
            user1id = context.args[0][1:]
            user2id = context.args[1][1:]

        user1, user2 = await asyncio.gather(
            getUserProfilePhoto(user1id),
            getUserProfilePhoto(user2id),
        )
        if user2 is None or user1 is None:
            await update.message.reply_text("坏掉了，可能是没照片。")
            return

        tmpfile = getEnvSafe("CACHE_DIR") + f"tmp/Love/{uuid.uuid4().hex}.webp"
        try:
            await asyncio.to_thread(makeLove, user1id, user2id, imageType, tmpfile)
            with open(tmpfile, 'rb') as sticker:
                await update.message.reply_sticker(sticker)
        except Exception:
            logger.exception("Failed to generate love image")
            await update.message.reply_text("坏掉了，生成图片失败。")
        finally:
            if os.path.exists(tmpfile):
                os.remove(tmpfile)


handlers = [CommandHandler("love", love, block=False), CommandHandler(
    "tie", love, block=False), CommandHandler("breed", breed, block=False)]
