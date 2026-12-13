import numpy as np
import pytest

from findmusic import find_song, save_database


def _make_db(twinkle):
    """load_database 포맷으로 두 개의 페이크 db 생성"""
    return [
        {"id": "down", "title": "내려가는 음", "artist": "test", "url": "", "melody": np.arange(72, 52, -1.0)},
        {"id": "twinkle", "title": "Twinkle Twinkle Little Star", "artist": "test", "url": "", "melody": twinkle},
    ]


# 녹음 파일 없을때
def test_find_song_missing_file(tmp_path, twinkle):
    with pytest.raises(FileNotFoundError):
        find_song(tmp_path / "missing.wav", _make_db(twinkle))


# 정상 처리
def test_find_song_returns_best_match(make_hum_wav, twinkle, monkeypatch):
    monkeypatch.setattr("findmusic.core.extract_melody", lambda y, sr: twinkle[4:28] + 3)
    path = make_hum_wav([60, 62, 64])

    result = find_song(path, _make_db(twinkle), top_k=1)

    assert len(result) == 1
    assert result[0]["id"] == "twinkle"


# 녹음 파일에 멜로디가 없을 때
def test_find_song_no_melody(make_hum_wav, twinkle, monkeypatch):
    def no_melody(y, sr):
        raise ValueError("no voiced frames")

    monkeypatch.setattr("findmusic.core.extract_melody", no_melody)
    with pytest.raises(ValueError):
        find_song(make_hum_wav([60]), _make_db(twinkle))


# 잡음만 있거나 너무 짧게 부르면 MIN_QUERY_FRAMES 미만이라 ValueError
def test_find_song_rejects_short_melody(make_hum_wav, twinkle, monkeypatch):
    monkeypatch.setattr("findmusic.core.extract_melody", lambda y, sr: twinkle[:10])

    with pytest.raises(ValueError, match="too short"):
        find_song(make_hum_wav([60]), _make_db(twinkle))


# DB 목록 대신 save_database로 저장한 폴더 경로를 넘겨도 됨
def test_find_song_accepts_db_folder(tmp_path, make_hum_wav, twinkle, monkeypatch):
    monkeypatch.setattr("findmusic.core.extract_melody", lambda y, sr: twinkle[4:28] + 3)
    folder = save_database(_make_db(twinkle), tmp_path / "db")

    result = find_song(make_hum_wav([60, 62, 64]), str(folder), top_k=1)

    assert result[0]["id"] == "twinkle"