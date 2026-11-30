import numpy as np
import pytest

from findmusic import match_score, normalize_melody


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
