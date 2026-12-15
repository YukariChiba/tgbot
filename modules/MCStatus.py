import asyncio
import base64
import logging

from mcstatus import JavaServer as MinecraftServer
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import CommandHandler, ContextTypes

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("MCStatus Plugin Loaded!")


def args_check(args: list[str]):
    if len(args) == 1 or len(args) == 2:
        if len(args) == 2:
            if not args[1].isnumeric():
                return False
            elif int(args[1]) > 65535 or int(args[1]) < 1:
                return False
        return True
    else:
        return False


def _query_server(server: MinecraftServer):
    return server.query(), server.status()


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    port = 25565
    if context.args and args_check(context.args):
        if len(context.args) == 2:
            port = int(context.args[1])
        server = MinecraftServer.lookup("{}:{}".format(context.args[0], port))
        try:
            await context.bot.sendChatAction(
                chat_id=update.message.chat_id, action=ChatAction.TYPING)
            query, status = await asyncio.wait_for(
                asyncio.to_thread(_query_server, server), timeout=15
            )
            address = escape_markdown("{}:{}".format(context.args[0], port))
            if status.icon:
                favicon_image = base64.b64decode(
                    status.icon.replace("data:image/png;base64,", ""))
                await update.message.reply_photo(favicon_image, caption="Status for `{}`\n*Version*: `{} - {}`\n*MOTD*: `{}`\n*Players*: `{}`".format(
                    address,
                    escape_markdown(query.software.brand),
                    escape_markdown(query.software.version),
                    escape_markdown(query.motd),
                    escape_markdown(", ".join(query.players.list))), parse_mode='Markdown')
            else:
                await update.message.reply_text("Status for `{}`\n*Version*: `{} - {}`\n*MOTD*: `{}`\n*Players*: `{}`".format(
                    address,
                    escape_markdown(query.software.brand),
                    escape_markdown(query.software.version),
                    escape_markdown(query.motd),
                    escape_markdown(", ".join(query.players.list))), parse_mode='Markdown')
        except Exception:
            try:
                status = await asyncio.wait_for(
                    asyncio.to_thread(server.status), timeout=10
                )
                address = escape_markdown("{}:{}".format(context.args[0], port))
                if status.icon:
                    favicon_image = base64.b64decode(
                        status.icon.replace("data:image/png;base64,", ""))
                    await update.message.reply_photo(favicon_image, caption="Status for `{}`\n*Version*: `{}`\n*Players*: `{}/{}`".format(
                        address,
                        escape_markdown(status.version.name),
                        status.players.online,
                        status.players.max), parse_mode='Markdown')
                else:
                    await update.message.reply_text("Status for `{}`\n*Version*: `{}`\n*Players*: `{}/{}`".format(
                        address,
                        escape_markdown(status.version.name),
                        status.players.online,
                        status.players.max), parse_mode='Markdown')
            except Exception:
                logger.exception("Minecraft status query failed")
                await update.message.reply_text(
                    "`Server Error.`", parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*Get the status of Minecraft server.*\nUsage: `/mcstatus <Server> [Port]`.", parse_mode='Markdown')


handlers = [CommandHandler("mcstatus", run, block=False)]
