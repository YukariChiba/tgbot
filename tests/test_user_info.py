from types import SimpleNamespace

from utils.userInfo import getChannelName, getUserName


def test_get_user_name():
    assert getUserName(SimpleNamespace(first_name="Ada", last_name="Lovelace")) == "Ada Lovelace"
    assert getUserName(SimpleNamespace(first_name="Ada", last_name=None)) == "Ada"
    assert getUserName(SimpleNamespace(first_name=None, last_name=None)) == "Anonymous"


def test_get_channel_name():
    assert getChannelName(SimpleNamespace(title="Channel", username="channel")) == "Channel"
    assert getChannelName(SimpleNamespace(title=None, username="channel")) == "channel"
    assert getChannelName(SimpleNamespace(title=None, username=None)) == "Unknown"
