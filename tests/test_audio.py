import numpy as np
import pytest

from findmusic import load_audio
from findmusic.constants import SAMPLE_RATE


def test_load_audio_returns_mono_float32(make_hum_wav):
    # 3개의 음을 0.5초씩 부른 wav 파일을 만들어서 불러오면 1차원 float32 배열이 나와야 함
    path = make_hum_wav([60, 62, 64], seconds_per_note=0.5)
    waveform = load_audio(path)

    assert waveform.ndim == 1
    assert waveform.dtype == np.float32
    assert len(waveform) == int(1.5 * SAMPLE_RATE)


def test_load_audio_resamples_to_target_rate(make_hum_wav):
    # 16,001Hz로 샘플링된 오디오를 불러오면 16,000Hz로 리샘플링되어야 함
    path = make_hum_wav([60], seconds_per_note=1.0, sr=16_001)
    waveform = load_audio(path)

    assert abs(len(waveform) - SAMPLE_RATE) <= 1


def test_load_audio_missing_file(tmp_path):
    # 파일이 없으면 FileNotFoundError가 발생해야 함
    with pytest.raises(FileNotFoundError):
        load_audio(tmp_path / "missing.wav")


def test_load_audio_rejects_other_extension(tmp_path):
    # .txt 파일을 불러오면 ValueError가 발생해야 함
    path = tmp_path / "notes.txt"
    path.write_text("not audio", encoding="utf-8")

    with pytest.raises(ValueError):
        load_audio(path)
