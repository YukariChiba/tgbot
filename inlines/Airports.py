import csv
import logging
import os
from uuid import uuid4

from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

from utils.init import getEnvSafe
from utils.telegramText import escape_markdown

logger = logging.getLogger(__name__)

enabled = True

airports = []
airports_by_icao = {}
airports_by_iata = {}


def load():
    global airports, airports_by_icao, airports_by_iata
    with open(getEnvSafe("MODULE_INLINE_AIRPORTDATA"), newline='') as csvfile:
        reader = csv.reader(csvfile, delimiter=',', quotechar='"')
        headers = next(reader)
        airports = [{h: x for (h, x) in zip(headers, row, strict=False)} for row in reader]
    airports_by_icao = {p["icao"].upper(): p for p in airports if p.get("icao")}
    airports_by_iata = {p["iata"].upper(): p for p in airports if p.get("iata")}
    logger.info("Airports Inline Plugin Loaded!")


def filter(arg: str):
    if arg == "":
        return False
    elif not arg.isalnum() or not (len(arg) == 4 or len(arg) == 3):
        return False
    elif len(arg) == 4:
        return arg.upper() in airports_by_icao
    else:
        return arg.upper() in airports_by_iata


def queryICAO(code: str):
    if len(code) == 4:
        airport = airports_by_icao.get(code.upper())
    else:
        airport = airports_by_iata.get(code.upper())
    if airport is None:
        return ""
    return {
        "string": "*{airport}*\n*IATA:* `{iata}`\n*ICAO:* `{icao}`\n*Region:* {region_name}\n*Country:* {country_code}".format(
            airport=escape_markdown(airport.get("airport", "")),
            iata=escape_markdown(airport.get("iata", "")),
            icao=escape_markdown(airport.get("icao", "")),
            region_name=escape_markdown(airport.get("region_name", "")),
            country_code=escape_markdown(airport.get("country_code", "")),
        ),
        "desc": airport.get("airport", ""),
    }


def run(querybody: InlineQuery, _: object) -> InlineQueryResultArticle | None:
    ICAO = queryICAO(querybody.query)
    if ICAO == "":
        return None
    return_val = InlineQueryResultArticle(
        id=str(uuid4()), title="机场 ICAO 查询", input_message_content=InputTextMessageContent(message_text=ICAO["string"], parse_mode='Markdown'), description=(querybody.query + ": " + ICAO["desc"]), thumbnail_url=os.getenv("MODULE_INLINE_AIRPORT_AVATAR"))
    return return_val
