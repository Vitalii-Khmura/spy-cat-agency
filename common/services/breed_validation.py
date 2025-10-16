import logging
from typing import Iterable

from django.core.cache import cache

from common.http.cat_api_client import BREEDS_CACHE_KEY, fetch_breeds

logger = logging.getLogger(__name__)


def is_valid_breed(breed_name: str) -> bool:
    name = (breed_name or "").strip().lower()
    if not name:
        return False

    breeds: Iterable[str]
    breeds = cache.get(BREEDS_CACHE_KEY)
    if breeds is None:
        try:
            breeds = fetch_breeds()
        except Exception:
            cached = cache.get(BREEDS_CACHE_KEY)
            if cached is None:
                return False
            breeds = cached

    normalized = {b.strip().lower() for b in breeds if b}
    return name in normalized


