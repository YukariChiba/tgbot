import asyncio
import logging
import os
import uuid
from datetime import datetime, timedelta, timezone
from http.client import HTTPResponse
from typing import cast
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup as BS

from utils.init import getEnvSafe

logger = logging.getLogger(__name__)

USER_AGENT = "tgbot@YukariChiba/1.0"


def validFile(file: str, delta: timedelta):
    cutoff = datetime.now(timezone.utc) - delta
    mtime = datetime.fromtimestamp(os.path.getmtime(file), timezone.utc)
    return mtime >= cutoff


def _downloadProfilePhoto(user: str):
    cache_dir = getEnvSafe("CACHE_DIR") + "user_photo"
    file_id = os.path.join(cache_dir, user.lower())
    if os.path.isfile(file_id) and validFile(
        file_id, timedelta(days=int(getEnvSafe("USER_PHOTO_VALID_DAYS")))
    ):
        return True

    try:
        request = Request(
            "https://t.me/" + user,
            headers={"User-Agent": USER_AGENT},
        )
        with cast(HTTPResponse, urlopen(request, timeout=10)) as response:
            if response.status != 200:
                return None
            page = response.read()
        soup = BS(page, "html.parser")
        image = soup.find("img", {"class": "tgme_page_photo_image"})
        if image is None:
            return None
        image_src = image.get("src")
        if not isinstance(image_src, str) or not image_src:
            return None

        image_request = Request(
            image_src,
            headers={"User-Agent": USER_AGENT},
        )
        with cast(HTTPResponse, urlopen(image_request, timeout=10)) as response:
            if response.status != 200:
                return None
            data = response.read()

        os.makedirs(cache_dir, exist_ok=True)
        tmp_file = f"{file_id}.{uuid.uuid4().hex}.tmp"
        try:
            with open(tmp_file, "wb") as f:
                f.write(data)
            os.replace(tmp_file, file_id)
        finally:
            if os.path.exists(tmp_file):
                os.remove(tmp_file)
        return True
    except Exception:
        logger.exception("Failed to fetch profile photo for %s", user)
        return None


async def getUserProfilePhoto(user: str):
    return await asyncio.to_thread(_downloadProfilePhoto, user)
