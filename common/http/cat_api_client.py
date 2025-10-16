from typing import List

import requests
from django.core.cache import cache
from common.env import (
    CAT_API_BASE_URL,
    CAT_API_BREEDS_PATH,
    CAT_API_BREEDS_TTL_SECONDS,
    CAT_API_TIMEOUT_SECONDS,
)


BREEDS_CACHE_KEY = "cat_breeds:list"


def fetch_breeds() -> List[str]:
    cached = cache.get(BREEDS_CACHE_KEY)
    if cached is not None:
        return cached

    url = f"{CAT_API_BASE_URL.rstrip('/')}{CAT_API_BREEDS_PATH}"
    resp = requests.get(url, timeout=CAT_API_TIMEOUT_SECONDS)
    resp.raise_for_status()
    data = resp.json()

    names = [str(item.get("name", "")).strip() for item in data if isinstance(item, dict)]
    names = [n for n in names if n]
    cache.set(BREEDS_CACHE_KEY, names, timeout=CAT_API_BREEDS_TTL_SECONDS)
    return names


