from datetime import date
import requests


SEARCH_URL = "https://openlibrary.org/search.json"
COVER_URL = "https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
TIMEOUT = 5

FIELDS = ",".join([
    "key", "title", "author_name", "first_publish_year",
    "isbn", "cover_i", "number_of_pages_median", "publisher",
])


def _first(value):
    """Open Library returns lists for many fields. Take the first item or None."""
    if not value:
        return None
    return value[0] if isinstance(value, list) else value


def _to_date(year):
    """Open Library gives a year int; our model wants a date."""
    try:
        return date(int(year), 1, 1) if year else None
    except (ValueError, TypeError):
        return None


def _normalize(doc):
    """Turn one Open Library result into a flat dict matching our Book fields."""
    cover_id = doc.get("cover_i")
    return {
        "title": doc.get("title") or "",
        "author": _first(doc.get("author_name")) or "",
        "isbn": _first(doc.get("isbn")),
        "publication_date": _to_date(doc.get("first_publish_year")),
        "page_count": doc.get("number_of_pages_median"),
        "publisher": _first(doc.get("publisher")) or "",
        "cover_url": COVER_URL.format(cover_id=cover_id) if cover_id else "",
    }


def search(query, limit=10):
    """Return a list of normalized dicts. Empty list on any failure."""
    if not query or not query.strip():
        return []

    try:
        resp = requests.get(
            SEARCH_URL,
            params={"q": query.strip(), "limit": limit, "fields": FIELDS},
            timeout=TIMEOUT,
        )
        resp.raise_for_status()
        docs = resp.json().get("docs", [])
    except (requests.RequestException, ValueError):
        return []

    return [_normalize(d) for d in docs]