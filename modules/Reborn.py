import json
import logging
import random
from typing import TypedDict, cast

from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

class _CountryWeight(TypedDict):
    name: str
    weight: str


prob_list: list[_CountryWeight] = []


def load():
    global prob_list
    with open("data/Reborn/rate.json") as f:
        prob_list = cast(list[_CountryWeight], json.load(f))
    logger.info("Reborn Plugin Loaded!")


def random_country(rng: random.Random) -> str:
    return rng.choices(
        population=[i["name"] for i in prob_list],
        weights=[float(i["weight"]) for i in prob_list],
        k=1
    )[0]


def random_gender(rng: random.Random) -> str:
    return rng.choices(
        population=["男孩子", "女孩子", "雌雄同体"],
        weights=[0.50707, 0.48292, 0.01001],
        k=1
    )[0]


def random_all(rng: random.Random | None = None) -> str:
    if rng is None:
        rng = random.Random()
    if rng.random() > 0.1:
        country = escape_markdown(random_country(rng))
        gender = escape_markdown(random_gender(rng))
        return "投胎成功！\n您出生在 *{}*, 是 *{}*。".format(country, gender)
    else:
        return "投胎失败！\n您没能活到出生，祝您下次好运！"


def checkarg(arg: list[str]) -> int | None:
    if len(arg) == 0:
        return random.randint(0, 100000)
    if len(arg) == 1:
        if len(arg[0]) <= 20 and arg[0].isdigit():
            return int(arg[0])
    return None


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    seed = checkarg(context.args or [])
    if seed is None:
        await update.message.reply_text(
            "*Give you a chance to reborn.*\nUsage: `/reborn [seed]`.", parse_mode='Markdown')
    else:
        rng = random.Random(seed)
        await update.message.reply_text(random_all(rng), parse_mode='Markdown')


handlers = [CommandHandler("reborn", run, block=False)]


def test():
    load()
    print(random_all())


if __name__ == "__main__":
    test()
