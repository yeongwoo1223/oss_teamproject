
import pretty_midi
import pytest
import numpy as np

from findmusic import (
    build_reference,
    save_database,
    load_database,
)


def _write_midi(path, notes, seconds_per_note=0.5):
    """Write a one-track MIDI file with one note after another."""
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


# normal: C4, D4, E4 for 0.5 s each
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


# save_database and load_database tests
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
