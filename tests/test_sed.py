import asyncio
from types import SimpleNamespace
from typing import cast

from telegram import Update
from telegram.ext import ContextTypes

from modules import Sed


class FakeMessage:
    text: str | None
    reply_to_message: SimpleNamespace | None
    replies: list[tuple[str, dict[str, object]]]

    def __init__(
        self,
        text: str | None = None,
        reply_to_message: SimpleNamespace | None = None,
    ) -> None:
        self.text = text
        self.reply_to_message = reply_to_message
        self.replies = []

    async def reply_text(self, text: str, **kwargs: object) -> None:
        self.replies.append((text, kwargs))


def _run(
    args: list[str],
    message_text: str | None = None,
    reply_text: str | None = None,
) -> list[tuple[str, dict[str, object]]]:
    reply_to = SimpleNamespace(text=reply_text) if reply_text is not None else None
    message = FakeMessage(text=message_text, reply_to_message=reply_to)
    update = SimpleNamespace(message=message)
    context = SimpleNamespace(args=args)
    asyncio.run(
        Sed.run(
            cast(Update, cast(object, update)),
            cast(ContextTypes.DEFAULT_TYPE, cast(object, context)),
        )
    )
    return message.replies


def test_sed_requires_reply_and_two_args():
    replies = _run(["a", "b"])
    assert len(replies) == 1
    assert "Usage" in replies[0][0]


def test_sed_invalid_regex():
    replies = _run(["[", "x"], reply_text="hello")
    assert replies[-1][0] == "`Error: Invalid regex.`"


def test_sed_replaces_text():
    replies = _run(["hello", "hi"], reply_text="hello world")
    assert "hi world" in replies[-1][0]


def test_sed_rejects_long_keyword():
    replies = _run(["a" * 18, "b"], reply_text="hello")
    assert replies[-1][0] == "`Error: Keyword too long.`"
