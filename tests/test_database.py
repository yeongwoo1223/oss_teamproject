import pretty_midi
import pytest

from findmusic import build_reference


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