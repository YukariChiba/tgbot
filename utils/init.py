import logging
import os
from pathlib import Path

from dotenv import load_dotenv

DEFAULT_ENV: dict[str, str] = {
    "LOG_LEVEL": "INFO",
    "LC_ALL": "en_US.UTF-8",
    "BOTAVATAR": "https://i.loli.net/2020/12/26/XSlNVTwpskZeE2L.jpg",
    "USER_PHOTO_VALID_DAYS": "7",
    "CACHE_DIR": "cache/",
    "MODULE_TRACE_BIN": "/tmp/traceroute",
    "MODULE_PEER_FILES": "data/Peers/",
    "MODULE_LOVE_BASEIMAGE": "data/Love/love.png",
    "MODULE_LOVE_TEXTFONT": "data/Love/font.ttf",
    "MODULE_LOVE_BREEDBASEIMAGE": "data/Love/breed.png",
    "MODULE_TMDB_LANG": "zh-CN",
    "MODULE_INLINE_CACHETIME": "20",
    "MODULE_INLINE_AIRPORTDATA": "data/Airports/airports.csv",
    "MODULE_INLINE_AIRPORT_AVATAR": "https://i.loli.net/2020/12/26/w7FdGTy6KIqbWu8.jpg",
    "MODULE_INLINE_DJT_JSON": "data/DJT/DJT.json",
    "MODULE_INLINE_ASINFO_TPL": "data/ASInfo/tpl.md",
    "MODULE_INLINE_DICE_AVATAR": "https://i.loli.net/2021/05/09/HRnrJkA5uIhxygD.png",
    "MODULE_DRESS_DATA": "data/Dress/dress.json",
    "MODULE_DRESS_LITE_DATA": "data/Dress/dress.lite.json",
    "MODULE_DRESS_VOTE_DATA": "data/Dress/vote.json",
    "MODULE_MAKEQUOTE_BASEIMAGE": "data/MakeQuote/tpl.png",
    "MODULE_MAKEQUOTE_TEXTFONT": "data/MakeQuote/font.ttc",
    "MODULE_MAKEQUOTE_USERFONT": "data/MakeQuote/user.ttc",
    "MODULE_MAKEQUOTE_CODEFONT": "data/MakeQuote/code.ttf",
}


def load_env():
    load_dotenv()
    for key, value in DEFAULT_ENV.items():
        os.environ.setdefault(key, value)


def getEnvSafe(env: str):
    ret = os.getenv(env)
    if ret is None or ret == "":
        ret = DEFAULT_ENV.get(env)
    if ret is None or ret == "":
        raise RuntimeError(f"Missing required environment variable: {env}")
    return ret


def setup_logging():
    level_name = os.getenv("LOG_LEVEL", DEFAULT_ENV["LOG_LEVEL"]).upper()
    level = getattr(logging, level_name, logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def chk_dir(dir: str):
    Path(dir).mkdir(parents=True, exist_ok=True)


def init():
    chk_dir(getEnvSafe("CACHE_DIR"))
    chk_dir(getEnvSafe("CACHE_DIR") + "/tmp")
    chk_dir(getEnvSafe("CACHE_DIR") + "/user_photo")


load_env()
