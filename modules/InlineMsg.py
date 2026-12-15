import asyncio
import logging
from collections.abc import Sequence
from typing import cast

from telegram import InlineQueryResult, Update
from telegram.ext import ContextTypes, InlineQueryHandler

import inlines as inline_plugins
from utils.init import getEnvSafe

logger = logging.getLogger(__name__)

enabled = True

INLINE_TIMEOUT_SECONDS = 8


def load():
    for plugin in inline_plugins.plugins:
        if plugin.enabled:
            plugin.load()
    logger.info("Inline Plugin Loaded!")


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.inline_query
    if query is None:
        return
    results: list[InlineQueryResult] = []
    cache_time = int(getEnvSafe("MODULE_INLINE_CACHETIME"))
    for plugin in inline_plugins.plugins:
        if not plugin.enabled:
            continue
        try:
            if not plugin.filter(query.query):
                continue
        except Exception:
            logger.exception("Inline plugin %s filter failed", plugin.__name__)
            continue

        try:
            return_message: object = await asyncio.wait_for(
                asyncio.to_thread(plugin.run, query, context),
                timeout=INLINE_TIMEOUT_SECONDS,
            )
        except Exception:
            logger.exception("Inline plugin %s run failed", plugin.__name__)
            continue

        if return_message is None or return_message == "":
            continue
        if isinstance(return_message, (list, tuple)):
            results.extend(
                item for item in cast(Sequence[InlineQueryResult], return_message) if item
            )
        else:
            results.append(cast(InlineQueryResult, return_message))
        if getattr(plugin, "NOCACHE", False):
            cache_time = 0

    await query.answer(
        results[:50], cache_time=cache_time, is_personal=True
    )


handlers = [InlineQueryHandler(run, block=False)]
