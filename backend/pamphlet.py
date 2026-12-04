"""Helpers for the career pamphlet page opened from the QR code."""

from urllib.parse import urlsplit


def safe_job_url(url):
    try:
        parsed = urlsplit(url or "")
        return url if parsed.scheme == "https" and parsed.hostname in {
            "www.mycareersfuture.gov.sg", "mycareersfuture.gov.sg"
        } else None
    except ValueError:
        return None
