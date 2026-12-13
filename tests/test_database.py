import numpy as np
import pretty_midi
import pytest

from findmusic import (
    build_reference,
    save_database,
    load_database,
)


def _write_midi(path, notes, seconds_per_note=0.5):
    """음을 하나씩 이어 붙인 트랙 하나짜리 MIDI 파일을 씀"""
    midi = pretty_midi.PrettyMIDI()
    piano = pretty_midi.Instrument(program=0)

    for i, pitch in enumerate(notes):
        start = i * seconds_per_note
        piano.notes.append(
            pretty_midi.Note(
                velocity=100,
                pitch=pitch,
                start=start,
                end=start + seconds_per_note
            )
        )

    midi.instruments.append(piano)
    midi.write(str(path))
    return path


# 정상: C4, D4, E4를 0.5초씩
def test_build_reference_reads_notes(tmp_path):
    path = _write_midi(tmp_path / "cde.mid", [60, 62, 64])

    assert build_reference(path).tolist() == (
        [60.0] * 5 + [62.0] * 5 + [64.0] * 5
    )


def test_build_reference_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_reference(tmp_path / "nope.mid")


def test_build_reference_rejects_empty_midi(tmp_path):
    path = tmp_path / "empty.mid"
    pretty_midi.PrettyMIDI().write(str(path))

    with pytest.raises(ValueError):
        build_reference(path)


# save_database, load_database 테스트
def test_save_and_load_database(tmp_path):
    songs = [{
        "id": "song1",
        "title": "테스트 곡",
        "artist": "테스트 가수",
        "url": "https://example.com",
        "melody": np.array([60, 62, 64])
    }]

    save_database(songs, tmp_path)
    loaded = load_database(tmp_path)

    assert len(loaded) == 1
    assert loaded[0]["id"] == "song1"
    assert loaded[0]["title"] == "테스트 곡"
    assert loaded[0]["artist"] == "테스트 가수"
    assert loaded[0]["url"] == "https://example.com"

    np.testing.assert_array_equal(
        loaded[0]["melody"],
        songs[0]["melody"]
    )


def test_save_database_duplicate_ids(tmp_path):
    songs = [
        {
            "id": "song1",
            "title": "A",
            "artist": "A",
            "url": "",
            "melody": [60]
        },
        {
            "id": "song1",
            "title": "B",
            "artist": "B",
            "url": "",
            "melody": [62]
        }
    ]

    with pytest.raises(ValueError):
        save_database(songs, tmp_path)


def test_load_database_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_database(tmp_path)


def _song(**changes):
    song = {"id": "song1", "title": "A", "artist": "A", "url": "", "melody": [60.0, 62.0]}
    song.update(changes)
    return song


# 트랙이 여러 개면 음 높이 중앙값이 가장 높은 트랙(멜로디)을 고름
def test_build_reference_picks_melody_track(tmp_path):
    midi = pretty_midi.PrettyMIDI()
    accomp = pretty_midi.Instrument(program=0, name="accomp")
    melody = pretty_midi.Instrument(program=0, name="melody")
    for i in range(8):
        accomp.notes.append(pretty_midi.Note(velocity=80, pitch=48, start=i * 0.25, end=i * 0.25 + 0.25))
    for i, pitch in enumerate([60, 62]):
        melody.notes.append(pretty_midi.Note(velocity=100, pitch=pitch, start=i, end=i + 1))
    midi.instruments += [accomp, melody]
    path = tmp_path / "two.mid"
    midi.write(str(path))

    assert set(build_reference(path).tolist()) == {60.0, 62.0}
    assert set(build_reference(path, track="accomp").tolist()) == {48.0}
    assert set(build_reference(path, track=1).tolist()) == {60.0, 62.0}
    with pytest.raises(ValueError):
        build_reference(path, track="vocal")


def test_build_reference_rejects_broken_midi(tmp_path):
    path = tmp_path / "broken.mid"
    path.write_bytes(b"not a midi file")

    with pytest.raises(ValueError):
        build_reference(path)


# 잘못된 곡 목록은 ValueError, 폴더도 만들지 않음
@pytest.mark.parametrize("songs", [
    [],
    [_song(id="file")],
    [_song(id=3)],
    [_song(id="")],
    [_song(melody=[])],
    [{"id": "song1", "title": "A", "artist": "A", "melody": [60.0]}],
    [_song(), _song()],
])
def test_save_database_rejects_bad_songs(tmp_path, songs):
    with pytest.raises(ValueError):
        save_database(songs, tmp_path / "db")
    assert not (tmp_path / "db").exists()


def test_load_database_missing_melody(tmp_path):
    folder = save_database([_song()], tmp_path / "db")
    (folder / "songs.json").write_text(
        '[{"id": "other", "title": "", "artist": "", "url": ""}]', encoding="utf-8"
    )

    with pytest.raises(ValueError):
        load_database(folder)


# track 번호가 음수면 뒤에서부터 세지 않고 ValueError
def test_build_reference_rejects_negative_track(tmp_path):
    path = _write_midi(tmp_path / "cde.mid", [60, 62, 64])

    with pytest.raises(ValueError):
        build_reference(path, track=-1)


# songs.json의 곡 항목이 잘못되면 ValueError (목록이 아님, 딕셔너리가 아님, 키 누락, id 중복)
@pytest.mark.parametrize("text", [
    '{"id": "song1"}',
    '["song1"]',
    '[{"id": "song1", "title": "A", "artist": "A"}]',
    '[{"id": "song1", "title": "A", "artist": "A", "url": ""}, {"id": "song1", "title": "B", "artist": "B", "url": ""}]',
])
def test_load_database_rejects_bad_songs_json(tmp_path, text):
    folder = save_database([_song()], tmp_path / "db")
    (folder / "songs.json").write_text(text, encoding="utf-8")

    with pytest.raises(ValueError):
        load_database(folder)