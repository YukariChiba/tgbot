import inspect
from types import SimpleNamespace
from typing import cast

import pytest
from telegram import InlineQueryResultArticle, InputTextMessageContent
from telegram._inline.inlinequery import InlineQuery

import inlines
from inlines import (
    CIDR,
    DJT,
    HHSH,
    Airports,
    ASInfo,
    Dice,
    Hitokoto,
    YesOrNot,
)


def _query(text: str) -> InlineQuery:
    return cast(InlineQuery, cast(object, SimpleNamespace(query=text)))


def _content(result: InlineQueryResultArticle | None) -> InputTextMessageContent:
    assert result is not None
    return cast(InputTextMessageContent, result.input_message_content)


def test_all_inline_run_functions_accept_query_and_context():
    for plugin in inlines.plugins:
        params = [
            p for p in inspect.signature(plugin.run).parameters.values()
            if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
        ]
        assert len(params) == 2, plugin.__name__


def test_cidr_filter_and_output():
    assert CIDR.filter("192.168.1.10/24")
    assert not CIDR.filter("not-a-cidr")
    result = CIDR.getCIDR("192.168.1.10/24")
    assert "192.168.1.0/24" in result
    assert "255.255.255.0" in result


def test_dice_filter_and_output():
    assert Dice.filter("1d6")
    assert not Dice.filter("not-dice")
    assert not Dice.filter("21d6")
    result = Dice.getDice("1d6")
    assert "投掷了骰子" in result
    assert "总和为:" in result


def test_yes_or_not_filter_and_run():
    assert YesOrNot.filter("这样可以吗?")
    assert YesOrNot.filter("这样可以吗？")
    assert not YesOrNot.filter("no question")
    result = YesOrNot.run(_query("a_b?"), None)
    assert "a\\_b?" in _content(result).message_text


def test_text_filters():
    assert ASInfo.filter("AS4242421331")
    assert not ASInfo.filter("ASabc")
    assert not ASInfo.filter("AS12")
    assert HHSH.filter("yyds")
    assert not HHSH.filter("two words")
    assert DJT.filter("")
    assert not DJT.filter("text")
    assert Hitokoto.filter("")
    assert not Hitokoto.filter("text")


def test_djt_run_uses_random_choice_and_escapes(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(DJT, "contentList", [{"content": "a_b"}])
    result = DJT.run(_query(""), None)
    assert _content(result).message_text == "a\\_b"


def test_airports_indexed_lookup(monkeypatch: pytest.MonkeyPatch):
    airport = {
        "icao": "ZUUU",
        "iata": "CTU",
        "airport": "Chengdu Shuangliu",
        "region_name": "Sichuan",
        "country_code": "CN",
    }
    monkeypatch.setattr(Airports, "airports_by_icao", {"ZUUU": airport})
    monkeypatch.setattr(Airports, "airports_by_iata", {"CTU": airport})
    assert Airports.filter("ZUUU")
    assert Airports.filter("CTU")
    assert not Airports.filter("XXXX")
    result = Airports.run(_query("ctu"), None)
    assert "Chengdu Shuangliu" in _content(result).message_text
