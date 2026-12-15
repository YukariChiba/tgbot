import ipaddress
import re

_HOSTNAME_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*\.?$"
)


def validate_host(target: str) -> bool:
    """Validate an IP address or DNS hostname before passing it to a subprocess."""
    if not target or len(target) > 253 or target.startswith("-"):
        return False
    if any(ch.isspace() or ord(ch) < 32 for ch in target):
        return False
    try:
        ipaddress.ip_address(target)
        return True
    except ValueError:
        return bool(_HOSTNAME_RE.fullmatch(target))


def truncate_output(text: str, limit: int = 3500) -> str:
    if len(text) <= limit:
        return text
    suffix = "\n... (truncated)"
    return text[: max(0, limit - len(suffix))] + suffix
