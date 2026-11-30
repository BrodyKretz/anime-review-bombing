import pytest

from collect import PAGE_SIZE, SCORE_BUCKETS, build_request_body, check_anime, collect_top_anime


def make_anime(anime_id, buckets=SCORE_BUCKETS):
    return {
        "id": anime_id,
        "stats": {"scoreDistribution": [{"score": score, "amount": 5} for score in buckets]},
    }


def fake_fetch(page):
    first_id = (page - 1) * PAGE_SIZE
    return [make_anime(first_id + offset) for offset in range(PAGE_SIZE)]


def test_request_body_carries_page_and_size():
    body = build_request_body(3)
    assert body["variables"] == {"page": 3, "perPage": PAGE_SIZE}


@pytest.mark.parametrize("page", [0, -1, "2", None])
def test_request_body_rejects_bad_page(page):
    with pytest.raises(ValueError):
        build_request_body(page)


def test_check_anime_accepts_all_ten_buckets():
    check_anime(make_anime(1))


def test_check_anime_rejects_missing_bucket():
    with pytest.raises(ValueError):
        check_anime(make_anime(1, buckets=SCORE_BUCKETS[1:]))


def test_collect_trims_to_requested_count():
    collected = collect_top_anime(anime_count=120, fetch=fake_fetch, pause=0)
    assert len(collected) == 120
    assert collected[-1]["id"] == 119


def test_collect_rejects_duplicate_anime():
    with pytest.raises(ValueError):
        collect_top_anime(anime_count=100, fetch=lambda page: fake_fetch(1), pause=0)
