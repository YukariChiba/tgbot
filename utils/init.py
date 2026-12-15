import logging
import os
from pathlib import Path


def getEnvSafe(env: str):
    ret = os.getenv(env)
    if ret is None or ret == "":
        raise RuntimeError(f"Missing required environment variable: {env}")
    return ret

def setup_logging():
    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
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
