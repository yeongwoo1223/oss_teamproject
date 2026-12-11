# 반영석 님 (파형 to 멜로디)
import numbers

import librosa
import numpy as np

from .constants import FMAX_HZ, FMIN_HZ, FRAME_RATE, SAMPLE_RATE


def extract_melody(y, sr=SAMPLE_RATE):
    """1차원 파형에서 유성음의 MIDI 음표 번호 배열을 추출함.

    pYIN으로 약 10ms 간격의 기본 주파수를 추적한 뒤 MIDI 번호로
    변환함. 100 // FRAME_RATE개씩 묶어 유성음의 중앙값을 구하고,
    무성음만 포함한 묶음은 결과에서 제외함.

    인자:
        y (numpy.ndarray): audio.preprocess가 반환한 1차원 실수 파형
        sr (int): 파형의 샘플링 레이트(Hz)

    리턴값:
        numpy.ndarray: MIDI 음표 번호로 구성된 1차원 float 배열

    에러처리:
        ValueError: 샘플링 레이트나 파형이 유효하지 않거나 유성음이 없는 경우
    """
    if isinstance(sr, bool) or not isinstance(sr, numbers.Integral) or sr < 100:
        raise ValueError("sr must be an integer of at least 100.")
    sr = int(sr)
    if FMAX_HZ > sr / 2:
        raise ValueError("sr must be at least twice FMAX_HZ.")

    if np.iscomplexobj(y):
        raise ValueError("y must contain real-valued samples.")

    y = np.asarray(y, dtype=np.float32)
    if y.ndim != 1:
        raise ValueError("y must be a 1-D waveform.")
    if y.size == 0:
        raise ValueError("y must not be empty.")
    if not np.isfinite(y).all():
        raise ValueError("y contains NaN or infinite values.")
    if y.size * FRAME_RATE < sr:
        raise ValueError("y is shorter than one melody frame.")

    f0, _, _ = librosa.pyin(
        y,
        fmin=FMIN_HZ,
        fmax=FMAX_HZ,
        sr=sr,
        hop_length=sr // 100,
        frame_length=max(2048, int(2 * sr / FMIN_HZ) + 2),
        fill_na=np.nan,
    )

    notes = librosa.hz_to_midi(f0)
    block = 100 // FRAME_RATE
    padding = -notes.size % block
    blocks = np.pad(notes, (0, padding), constant_values=np.nan).reshape(-1, block)
    voiced = np.isfinite(blocks).any(axis=1)
    if not voiced.any():
        raise ValueError("No voiced frames found in y.")

    return np.nanmedian(blocks[voiced], axis=1).astype(float)
