from types import SimpleNamespace
from typing import cast

from telegram import Chat, User

from utils.userInfo import getChannelName, getUserName


def _user(first_name: str | None, last_name: str | None) -> User:
    return cast(User, cast(object, SimpleNamespace(first_name=first_name, last_name=last_name)))


def _channel(title: str | None, username: str | None) -> Chat:
    return cast(Chat, cast(object, SimpleNamespace(title=title, username=username)))


def test_get_user_name():
    assert getUserName(_user("Ada", "Lovelace")) == "Ada Lovelace"
    assert getUserName(_user("Ada", None)) == "Ada"
    assert getUserName(_user(None, None)) == "Anonymous"


def test_get_channel_name():
    assert getChannelName(_channel("Channel", "channel")) == "Channel"
    assert getChannelName(_channel(None, "channel")) == "channel"
    assert getChannelName(_channel(None, None)) == "Unknown"
