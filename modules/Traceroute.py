import asyncio
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Message, Update
from telegram.constants import ChatAction
from telegram.ext import CallbackQueryHandler, CommandHandler, ContextTypes

from utils.init import getEnvSafe
from utils.net import truncate_output, validate_host
from utils.telegramText import escape_html

logger = logging.getLogger(__name__)

enabled = True

COMMAND_TIMEOUT_SECONDS = 45


def makeReplyMarkup(ip: str):
    callback_data = "/ping " + ip
    if len(callback_data.encode("utf-8")) > 64:
        return None
    keyboard = [
        [
            InlineKeyboardButton("Ping", callback_data=callback_data)
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def load():
    logger.info("Traceroute Plugin Loaded!")


async def _run_command(args: list[str], timeout: int = COMMAND_TIMEOUT_SECONDS) -> str:
    try:
        process = await asyncio.create_subprocess_exec(
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except FileNotFoundError:
        return "Error: Command not found."
    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(), timeout=timeout
        )
    except asyncio.TimeoutError:
        process.kill()
        await process.communicate()
        return "Error: Command timed out."
    result = stdout.decode("utf-8", errors="replace")
    if result == "":
        result = stderr.decode("utf-8", errors="replace")
    return truncate_output(result)


async def exec_trace(ip: str, protocol: int = 0):
    args = [getEnvSafe("MODULE_TRACE_BIN"), "-I"]
    if protocol:
        args.append("-" + str(protocol))
    args.append(ip)
    return await _run_command(args)


async def traceCallback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return
    await query.answer()
    message = query.message
    if not isinstance(message, Message):
        return
    await context.bot.sendChatAction(
        chat_id=message.chat_id, action=ChatAction.TYPING)
    if not query.data or not query.data.startswith("/trace "):
        return
    ip = query.data[len("/trace "):]
    if not validate_host(ip):
        await message.reply_text("`Error: Invalid host.`", parse_mode='Markdown')
        return
    result = await exec_trace(ip)
    await query.edit_message_reply_markup(reply_markup=None)
    await message.reply_text(
        "<pre>" + escape_html(result) + "</pre>", parse_mode='HTML')


async def trace(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args or len(context.args) != 1 or not validate_host(context.args[0]):
        await update.message.reply_text(
            "*Traceroute to a host.*\nUsage: `/trace {IP}`.", parse_mode='Markdown')
    else:
        await context.bot.sendChatAction(
            chat_id=update.message.chat_id, action=ChatAction.TYPING)
        result = await exec_trace(context.args[0])
        await update.message.reply_text(
            "<pre>" + escape_html(result) + "</pre>", parse_mode='HTML',
            reply_markup=makeReplyMarkup(context.args[0]))


async def trace4(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args or len(context.args) != 1 or not validate_host(context.args[0]):
        await update.message.reply_text(
            "*Traceroute to a host using IPv4.*\nUsage: `/trace4 {IP}`.", parse_mode='Markdown')
    else:
        await context.bot.sendChatAction(
            chat_id=update.message.chat_id, action=ChatAction.TYPING)
        result = await exec_trace(context.args[0], 4)
        await update.message.reply_text(
            "<pre>" + escape_html(result) + "</pre>", parse_mode='HTML',
            reply_markup=makeReplyMarkup(context.args[0]))


async def trace6(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not context.args or len(context.args) != 1 or not validate_host(context.args[0]):
        await update.message.reply_text(
            "*Traceroute to a host using IPv6.*\nUsage: `/trace6 {IP}`.", parse_mode='Markdown')
    else:
        await context.bot.sendChatAction(
            chat_id=update.message.chat_id, action=ChatAction.TYPING)
        result = await exec_trace(context.args[0], 6)
        await update.message.reply_text(
            "<pre>" + escape_html(result) + "</pre>", parse_mode='HTML',
            reply_markup=makeReplyMarkup(context.args[0]))


handlers = [CommandHandler("trace", trace, block=False),
            CommandHandler("trace4", trace4, block=False),
            CommandHandler("trace6", trace6, block=False),
            CallbackQueryHandler(traceCallback, pattern=r"^/trace ", block=False)]

if __name__ == "__main__":
    print(asyncio.run(exec_trace("1.1.1.1")))
