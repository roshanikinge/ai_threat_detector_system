"""
Optional high-reputation domain check to reduce false positives (e.g. google.com)
when the Random Forest was trained on a narrow or imbalanced CSV.

Disable with: DISABLE_TRUSTED_DOMAIN_ALLOWLIST=1
"""

import os
from typing import Optional
from urllib.parse import urlparse

# Registrable domains (no leading www.) for well-known sites.
TRUSTED_REGISTRABLE_DOMAINS = frozenset(
    {
        "google.com",
        "youtube.com",
        "gstatic.com",
        "googleusercontent.com",
        "microsoft.com",
        "live.com",
        "office.com",
        "bing.com",
        "apple.com",
        "icloud.com",
        "amazon.com",
        "facebook.com",
        "instagram.com",
        "meta.com",
        "twitter.com",
        "x.com",
        "wikipedia.org",
        "wikimedia.org",
        "github.com",
        "mozilla.org",
        "cloudflare.com",
        "linkedin.com",
        "netflix.com",
        "adobe.com",
        "paypal.com",
    }
)


def trusted_allowlist_enabled() -> bool:
    return os.getenv("DISABLE_TRUSTED_DOMAIN_ALLOWLIST", "").lower() not in (
        "1",
        "true",
        "yes",
        "on",
    )


def registrable_host(url: str) -> Optional[str]:
    u = (url or "").strip()
    if not u:
        return None
    if not u.lower().startswith(("http://", "https://")):
        u = "https://" + u
    try:
        host = urlparse(u).hostname
    except Exception:
        return None
    if not host:
        return None
    host = host.lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def is_trusted_registrable_domain(host: Optional[str]) -> bool:
    if not host:
        return False
    if host in TRUSTED_REGISTRABLE_DOMAINS:
        return True
    parts = host.split(".")
    if len(parts) >= 2:
        root = ".".join(parts[-2:])
        if root in TRUSTED_REGISTRABLE_DOMAINS:
            return True
    return False
