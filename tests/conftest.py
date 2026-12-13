"""여러 테스트에서 같이 쓰는 fixture. 테스트는 저장소 안의 파일을 읽거나 쓰지 않음"""
import numpy as np
import pytest
import soundfile as sf

from findmusic.constants import SAMPLE_RATE


def midi_to_hz(note):
    return 440.0 * 2 ** ((note - 69) / 12)


@pytest.fixture
def make_hum_wav(tmp_path):
    """합성 허밍(사인파 음)을 WAV 파일로 쓰는 함수를 반환함

    사용법: path = make_hum_wav([60, 62, 64], seconds_per_note=0.5)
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
    """반짝반짝 작은 별(Twinkle Twinkle Little Star) 첫 소절, 음마다 2프레임"""
    notes = [60, 60, 67, 67, 69, 69, 67, 65, 65, 64, 64, 62, 62, 60]
    return np.repeat(np.array(notes, dtype=float), 2)