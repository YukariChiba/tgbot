import html

_MARKDOWN_SPECIAL = str.maketrans({
    "\\": "\\\\",
    "_": "\\_",
    "*": "\\*",
    "[": "\\[",
    "`": "\\`",
})


def escape_markdown(text: object) -> str:
    """Escape user/content text for Telegram legacy Markdown parse mode."""
    return str(text).translate(_MARKDOWN_SPECIAL)


def escape_html(text: object) -> str:
    return html.escape(str(text), quote=False)
