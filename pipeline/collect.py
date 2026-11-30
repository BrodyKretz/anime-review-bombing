import json
import time
import urllib.request
from pathlib import Path

API_URL = "https://graphql.anilist.co"
PAGE_SIZE = 50
ANIME_COUNT = 500
SECONDS_BETWEEN_PAGES = 2.5
SCORE_BUCKETS = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
RAW_PATH = Path("data/raw/anilist_top500.json")

QUERY = """
query ($page: Int, $perPage: Int) {
  Page(page: $page, perPage: $perPage) {
    media(type: ANIME, sort: POPULARITY_DESC) {
      id
      title { romaji english }
      format
      seasonYear
      popularity
      meanScore
      genres
      studios(isMain: true) { nodes { id name } }
      stats { scoreDistribution { score amount } }
    }
  }
}
"""


def build_request_body(page, per_page=PAGE_SIZE):
    if not isinstance(page, int) or page < 1:
        raise ValueError(f"page must be a positive integer, got {page!r}")
    if not isinstance(per_page, int) or not 1 <= per_page <= 50:
        raise ValueError(f"per_page must be between 1 and 50, got {per_page!r}")
    return {"query": QUERY, "variables": {"page": page, "perPage": per_page}}


def fetch_page(page):
    body = json.dumps(build_request_body(page)).encode()
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            # AniList answers 403 to urllib's default User-Agent.
            "User-Agent": "anilist-score-collector/1.0",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    return payload["data"]["Page"]["media"]


def check_anime(anime):
    if not isinstance(anime, dict):
        raise TypeError(f"anime must be a dict, got {type(anime).__name__}")
    buckets = sorted(row["score"] for row in anime["stats"]["scoreDistribution"])
    if buckets != SCORE_BUCKETS:
        raise ValueError(f"anime {anime['id']} has score buckets {buckets}")


def collect_top_anime(anime_count=ANIME_COUNT, fetch=fetch_page, pause=SECONDS_BETWEEN_PAGES):
    if not isinstance(anime_count, int) or anime_count < 1:
        raise ValueError(f"anime_count must be a positive integer, got {anime_count!r}")
    page_count = -(-anime_count // PAGE_SIZE)
    collected = []
    for page in range(1, page_count + 1):
        collected.extend(fetch(page))
        print(f"page {page} of {page_count}: {len(collected)} anime")
        if page < page_count:
            time.sleep(pause)
    collected = collected[:anime_count]
    for anime in collected:
        check_anime(anime)
    anime_ids = {anime["id"] for anime in collected}
    if len(anime_ids) != anime_count:
        raise ValueError(f"expected {anime_count} unique anime, got {len(anime_ids)}")
    return collected


def main():
    top_anime = collect_top_anime()
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_PATH.write_text(json.dumps(top_anime, indent=1))
    print(f"saved {len(top_anime)} anime to {RAW_PATH}")


if __name__ == "__main__":
    main()
