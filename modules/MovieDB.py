import asyncio
import logging
import os

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes
from tmdbv3api import TV, Movie, TMDb

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

tmdb = TMDb()

tmdb_base_url = "https://image.tmdb.org/t/p/w500"


def load():
    global tmdb
    tmdb.api_key = os.getenv("MODULE_TMDB_KEY")
    tmdb.language = os.getenv("MODULE_TMDB_LANG")
    logger.info("MovieDB Plugin Loaded!")


async def run_tv(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    global tmdb
    arg = " ".join(context.args or [])
    if len(arg) >= 1 and len(arg) <= 40:
        try:
            show = await asyncio.wait_for(
                asyncio.to_thread(lambda: TV().search(arg)), timeout=15
            )
        except Exception:
            logger.exception("TMDB TV search failed")
            await update.message.reply_text(
                "`Error: Search failed.`", parse_mode='Markdown')
            return
        if len(show) > 0:
            show = show[0]
            returnText = "*Title*: {0}\n".format(escape_markdown(show.name))
            if show.overview:
                returnText = returnText + \
                    "*Overview*: {0}\n".format(escape_markdown(show.overview))
            if show.first_air_date:
                returnText = returnText + \
                    "*Date*: {0}\n".format(escape_markdown(show.first_air_date))
            returnText = returnText + \
                "[TMDB Link](https://www.themoviedb.org/tv/{0})".format(
                    show.id)
            if show.poster_path:
                await update.message.reply_photo(
                    tmdb_base_url + show.poster_path, caption=returnText, parse_mode='Markdown')
            else:
                await update.message.reply_text(returnText, parse_mode='Markdown')
        else:
            await update.message.reply_text(
                "`Error: Not Found`", parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*Search for a TV series.*\nUsage: `/tvseries {TV series name}`.", parse_mode='Markdown')


async def run_movie(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    global tmdb
    arg = " ".join(context.args or [])
    if len(arg) >= 1 and len(arg) <= 40:
        try:
            mv = await asyncio.wait_for(
                asyncio.to_thread(lambda: Movie().search(arg)), timeout=15
            )
        except Exception:
            logger.exception("TMDB movie search failed")
            await update.message.reply_text(
                "`Error: Search failed.`", parse_mode='Markdown')
            return
        if len(mv) > 0:
            mv = mv[0]
            returnText = "*Title*: {0}\n".format(escape_markdown(mv.title))
            if mv.overview:
                returnText = returnText + \
                    "*Overview*: {0}\n".format(escape_markdown(mv.overview))
            if mv.release_date:
                returnText = returnText + \
                    "*Date*: {0}\n".format(escape_markdown(mv.release_date))
            returnText = returnText + \
                "[TMDB Link](https://www.themoviedb.org/movie/{0})".format(
                    mv.id)
            if mv.poster_path:
                await update.message.reply_photo(
                    tmdb_base_url + mv.poster_path, caption=returnText, parse_mode='Markdown')
            else:
                await update.message.reply_text(returnText, parse_mode='Markdown')
        else:
            await update.message.reply_text(
                "`Error: Not Found`", parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*Search for a movie.*\nUsage: `/movie {movie name}`.", parse_mode='Markdown')


handlers = [CommandHandler("tvseries", run_tv, block=False),
            CommandHandler("movie", run_movie, block=False)]
