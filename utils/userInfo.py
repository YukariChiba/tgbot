def getUserName(user):
    parts = [part for part in (user.first_name, user.last_name) if part]
    if not parts:
        return "Anonymous"
    return " ".join(parts)


def getChannelName(channel):
    if channel.title:
        return channel.title
    if channel.username:
        return channel.username
    else:
        return "Unknown"
