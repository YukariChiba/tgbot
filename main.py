import logging

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, ContextTypes

import modules as bot_modules
from utils.init import getEnvSafe, init, setup_logging

load_dotenv()

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    error = context.error
    if error is not None:
        logger.error(
            "Unhandled exception while processing update",
            exc_info=(type(error), error, error.__traceback__),
        )
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "处理请求时发生错误，请稍后重试。"
            )
        except Exception:
            logger.exception("Failed to send error reply")


def main():
    application = Application.builder().token(getEnvSafe("BOTTOKEN")).build()
    application.add_error_handler(error_handler)
    for plugin in bot_modules.plugins:
        if plugin.enabled:
            plugin.load()
            for handler in plugin.handlers:
                application.add_handler(handler)
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    setup_logging()
    init()
    main()
