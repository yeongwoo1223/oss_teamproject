import numpy as np
import pytest
import soundfile as sf

from findmusic.constants import SAMPLE_RATE
from findmusic.pitch import extract_melody


def test_extract_melody_tracks_notes(make_hum_wav):
    path = make_hum_wav([60, 62, 64])
    waveform, sr = sf.read(path, dtype="float32")

    notes = extract_melody(waveform, sr)

    assert 13 <= notes.size <= 17
    assert round(float(np.median(notes[:4]))) == 60
    assert round(float(np.median(notes[-4:]))) == 64


def test_extract_melody_handles_short_note(make_hum_wav):
    path = make_hum_wav([60], seconds_per_note=0.2)
    waveform, sr = sf.read(path, dtype="float32")

    notes = extract_melody(waveform, sr)

    assert 1 <= notes.size <= 3
    assert round(float(np.median(notes))) == 60


def test_extract_melody_rejects_silence():
    with pytest.raises(ValueError, match="No voiced frames"):
        extract_melody(np.zeros(SAMPLE_RATE, dtype=np.float32))
