from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from . import settings
from .logger import logging


def _legacy_title(response):
    # DNAS 1.x puts the title last. Commas in the title are part of the name.
    soup = BeautifulSoup(response.content, "html.parser")
    text = (soup.body or soup).get_text()
    fields = text.strip().split(",", 6)
    if len(fields) == 7 and fields[1].strip() == "1":
        return fields[6]
    return None


def _stats_title(response):
    stats = response.json()
    if isinstance(stats, dict) and stats.get("streamstatus") in (1, "1"):
        return stats.get("songtitle")
    return None


def scraper():
    url = settings.config["shoutcast"]["url"]
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        if urlsplit(url).path.endswith("/7.html"):
            title = _legacy_title(response)
        else:
            title = _stats_title(response)
    except requests.RequestException:
        logging.warning("[shoutcast] could not read stream status, skipping this poll")
        return None

    if not isinstance(title, str) or not title.strip():
        logging.warning("[shoutcast] no current title, skipping this poll")
        return None

    now = " ".join(title.split())
    return {"now": now, "hash": hash(now)}


def register():
    logging.info("[shoutcast] reader registered.")
    return scraper
