from typing import Protocol


class _UserLike(Protocol):
    @property
    def first_name(self) -> str | None: ...

    @property
    def last_name(self) -> str | None: ...


class _ChannelLike(Protocol):
    @property
    def title(self) -> str | None: ...

    @property
    def username(self) -> str | None: ...


def getUserName(user: _UserLike) -> str:
    parts = [part for part in (user.first_name, user.last_name) if part]
    if not parts:
        return "Anonymous"
    return " ".join(parts)


def getChannelName(channel: _ChannelLike) -> str:
    if channel.title:
        return channel.title
    if channel.username:
        return channel.username
    else:
        return "Unknown"
