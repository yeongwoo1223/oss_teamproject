# AI 자동 생성 초안 그대로 놔둬 놓음. 후에 조정
"""Shared test fixtures. Tests never read or write files in the repository."""
import numpy as np
import pytest
import soundfile as sf

from findmusic.constants import SAMPLE_RATE


def midi_to_hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


@pytest.fixture
def make_hum_wav(tmp_path):
    """Return a function that writes a synthetic hum (sine tones) to a WAV file.

    Usage: path = make_hum_wav([60, 62, 64], seconds_per_note=0.5)
    """

    def _make(notes, seconds_per_note=0.5, sr=SAMPLE_RATE, name="hum.wav"):
        n = int(seconds_per_note * sr)
        t = np.arange(n) / sr
        y = np.concatenate([0.5 * np.sin(2 * np.pi * midi_to_hz(p) * t) for p in notes])
        path = tmp_path / name
        sf.write(path, y.astype(np.float32), sr)
        return path

    return _make


@pytest.fixture
def twinkle():
    """First phrase of 'Twinkle Twinkle Little Star', 2 frames per note."""
    notes = [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60]
    return np.repeat(np.array(notes, dtype=float), 2)
