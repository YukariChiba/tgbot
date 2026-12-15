import logging
import os
from uuid import uuid4

import requests
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True


def load():
    logger.info("ASInfo Inline Plugin Loaded!")


def filter(arg: str):
    if arg == "" or len(arg) < 5 or len(arg) > 12:
        return False
    else:
        return arg[2:].isnumeric() and (arg.startswith("AS") or arg.startswith("as"))


def resultText(obj, key):
    if key in obj:
        return escape_markdown(obj[key][0])
    else:
        return "Null"


def processResult(res):
    with open(getEnvSafe("MODULE_INLINE_ASINFO_TPL"), 'r') as file:
        tpl = file.read()
    asn = res["asn"]
    routes = res["routes"]
    return tpl.format(
        resultText(asn, "aut-num"),
        resultText(asn, "as-name"),
        resultText(asn, "mnt-by"),
        resultText(asn["contact-info"], "person"),
        resultText(asn["contact-info"], "contact"),
        escape_markdown("\n".join([x["route"][0] for x in routes["ipv4"]])),
        escape_markdown("\n".join([x["route6"][0] for x in routes["ipv6"]])),
    )


def getASN(asn):
    r = requests.get(
        'https://bgp-data.strexp.net/asn/AS' + asn + '.json', timeout=5)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()


def run(querybody: InlineQuery, context):
    try:
        asn_info = getASN(querybody.query[2:])
    except (requests.RequestException, ValueError):
        logger.exception("ASInfo lookup failed")
        return None
    if asn_info is None:
        return None
    try:
        text = processResult(asn_info)
    except (KeyError, IndexError, TypeError):
        logger.exception("Unexpected ASInfo response")
        return None
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="DN42 ASN", input_message_content=InputTextMessageContent(message_text=text, parse_mode='Markdown'), description=(querybody.query + " in DN42"), thumbnail_url=os.getenv("BOTAVATAR"))
    return return_val
