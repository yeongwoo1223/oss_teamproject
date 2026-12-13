import numpy as np
import pytest

from findmusic import match_score, matching, normalize_melody, rank_songs


# normalize_melody
def test_normalize_basic():
    assert normalize_melody([60, 62, 64]).tolist() == [-2.0, 0.0, 2.0]


def test_normalize_same_after_key_change():
    melody = [60, 62, 64, 62, 60]
    higher = [p + 7 for p in melody]
    assert normalize_melody(higher).tolist() == normalize_melody(melody).tolist()


def test_normalize_one_note():
    assert normalize_melody([69]).tolist() == [0.0]


def test_normalize_empty():
    with pytest.raises(ValueError):
        normalize_melody([])


# match_score
def test_score_same_song(twinkle):
    assert match_score(twinkle, twinkle) == 100.0


def test_score_part_in_other_key(twinkle):
    # 중간 부분만 5반음 높게 불러도 맞아야 함
    assert match_score(twinkle[10:20] + 5, twinkle) >= 99


def test_score_query_longer(twinkle):
    # 원곡보다 2배 느리게 부른 경우
    assert match_score(np.repeat(twinkle, 2), twinkle) >= 99


def test_score_other_song_lower(twinkle):
    other = np.arange(72, 52, -1.0)
    assert match_score(other, twinkle) < match_score(twinkle[4:24], twinkle)


def test_score_empty(twinkle):
    with pytest.raises(ValueError):
        match_score([], twinkle)


# rank_songs
def _make_db(twinkle):
    return [
        {"id": "down", "title": "내려가는 음", "artist": "test", "url": "", "melody": np.arange(72, 52, -1.0)},
        {"id": "twinkle", "title": "Twinkle Twinkle Little Star", "artist": "test", "url": "", "melody": twinkle},
        {"id": "up", "title": "올라가는 음", "artist": "test", "url": "", "melody": np.arange(52, 72, 1.0)},
    ]


def test_rank_finds_right_song(twinkle):
    # 키 바꿔서 일부만 불러도 1등이 원곡이어야 함
    result = rank_songs(twinkle[6:20] + 3, _make_db(twinkle), top_k=1)
    assert result[0]["id"] == "twinkle"


def test_rank_sorted_and_top_k(twinkle):
    result = rank_songs(twinkle, _make_db(twinkle), top_k=2)
    assert len(result) == 2
    assert result[0]["score"] >= result[1]["score"]


def test_rank_top_k_bigger_than_db(twinkle):
    assert len(rank_songs(twinkle, _make_db(twinkle), top_k=10)) == 3


def test_rank_result_keys(twinkle):
    result = rank_songs(twinkle, _make_db(twinkle))[0]
    assert set(result) == {"id", "title", "artist", "url", "score"}


def test_rank_empty_database(twinkle):
    with pytest.raises(ValueError):
        rank_songs(twinkle, [])


def test_rank_bad_top_k(twinkle):
    with pytest.raises(ValueError):
        rank_songs(twinkle, _make_db(twinkle), top_k=0)


def test_rank_keeps_db_order_on_tie(twinkle):
    # 점수가 같으면 DB에 먼저 들어있는 곡이 앞에 와야 함
    db = _make_db(twinkle)
    db.insert(0, {**db[1], "id": "twinkle_copy"})
    result = rank_songs(twinkle, db, top_k=2)
    assert [r["id"] for r in result] == ["twinkle_copy", "twinkle"]


@pytest.mark.parametrize("top_k", [1.5, "3", True])
def test_rank_top_k_must_be_int(twinkle, top_k):
    with pytest.raises(ValueError):
        rank_songs(twinkle, _make_db(twinkle), top_k=top_k)


def test_rank_prefers_same_rhythm():
    # 음 순서는 같고 리듬만 다른 두 곡: 같은 리듬으로 부른 곡이 1위여야 함 (STEP_PENALTY)
    notes = [60, 67, 69, 67, 65, 64]
    same_rhythm = np.repeat(np.array(notes, dtype=float), 4)
    other_rhythm = np.repeat(np.array(notes, dtype=float), [2, 6, 2, 6, 2, 6])
    db = [
        {"id": "other", "title": "", "artist": "", "url": "", "melody": other_rhythm},
        {"id": "same", "title": "", "artist": "", "url": "", "melody": same_rhythm},
    ]

    result = rank_songs(same_rhythm + 2, db, top_k=2)

    assert result[0]["id"] == "same"
    assert result[0]["score"] > result[1]["score"]


# _dtw_cost: 음을 늘이거나 줄일 때마다 STEP_PENALTY가 더해지는지 (전체 DTW, 부분 DTW 둘 다)
@pytest.mark.parametrize("query, reference, stretches", [
    ([0.0, 0.0, 1.0, 1.0], [0.0, 1.0], 2),        # 허밍이 원곡보다 김 -> subseq=False, 두 번 늘림
    ([0.0, 0.0, 1.0], [5.0, 0.0, 1.0, 5.0], 1),   # 허밍이 짧음 -> subseq=True, 한 번 늘림
    ([0.0, 1.0], [5.0, 0.0, 1.0, 5.0], 0),        # 원곡에 그대로 들어 있음 -> 비용 0
])
def test_dtw_cost_adds_step_penalty(query, reference, stretches):
    q = np.array(query)
    r = np.array(reference)

    cost, path = matching._dtw_cost(q, r, 0)
    assert cost == pytest.approx(stretches * matching.STEP_PENALTY / len(q))
    assert path is not None

    # backtrack=False는 경로만 안 만들고 비용은 같아야 함
    fast_cost, fast_path = matching._dtw_cost(q, r, 0, backtrack=False)
    assert fast_cost == pytest.approx(cost)
    assert fast_path is None


# 패널티를 0으로 두면 늘린 경로의 비용도 0 (비용이 패널티에서 나온다는 확인)
def test_dtw_cost_without_penalty(monkeypatch):
    monkeypatch.setattr(matching, "STEP_PENALTY", 0.0)

    cost, _ = matching._dtw_cost(np.array([0.0, 0.0, 1.0, 1.0]), np.array([0.0, 1.0]), 0)
    assert cost == 0.0