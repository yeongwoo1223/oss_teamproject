# 김기민 님 (오디오 전처리 과정)
from pathlib import Path
from numbers import Integral as Int

import librosa
import numpy as np
import soundfile as sf

from .constants import SAMPLE_RATE

def load_audio(path, sr=SAMPLE_RATE):    
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    if not path.is_file():
        raise ValueError(f"Path must point to a file: {path}")

    if path.suffix.lower() not in {".wav", ".mp3"}:
        raise ValueError("Only WAV and MP3 files are supported.")

    # 3. 샘플링률이 양의 정수인지 검사한다.
    if isinstance(sr, bool) or not isinstance(sr, Int) or sr <= 0:
        raise ValueError("sr must be a positive integer.")
    sr = int(sr)
    # 4. 파일을 읽으면서 모노 변환과 리샘플링을 수행한다. 25번의 조언의 LibsndfileError의 예외처리를 발생시킨다.
    try:
        y, _ = librosa.load(path, sr=sr, mono=True, dtype=np.float32)
    except sf.LibsndfileError as exc:
        raise ValueError(f"Could not read audio file: {path}") from exc

    # 5. 읽어 온 데이터가 유효한지 검사한다.
    if y.size == 0:
        raise ValueError("Audio file contains no samples.")

    if not np.isfinite(y).all():
        raise ValueError("Audio contains NaN or infinite values.")

    # 6. 범위를 초과하면 전체 파형을 같은 비율로 축소한다.
    peak = np.max(np.abs(y))
    if peak > 1.0:
        y = y / peak

    return y.astype(np.float32, copy=False)



def preprocess(y, sr=SAMPLE_RATE):
    if isinstance(sr, bool) or not isinstance(sr, Int) or sr <= 0:
        raise ValueError("sr must be a positive integer.")
    sr = int(sr)
    
    if np.iscomplexobj(y):
        raise ValueError("y must contain real-valued samples.") #다른 코드에서 함수 안에 이상한 값을 넣었을 때를 대비

    y = np.asarray(y, dtype=np.float32)

    if y.ndim != 1:
        raise ValueError("y must be a 1-D waveform.")

    if y.size == 0:
        raise ValueError("y must not be empty.")

    if not np.isfinite(y).all():
        raise ValueError("y contains NaN or infinite values.")

    # 2. 완전한 무음인지 확인한다.
    peak = np.max(np.abs(y))

    if peak == 0.0:
        raise ValueError("y contains only silence.")

    # 3. 매우 작은 소리에서도 무음 검사가 안정적으로 동작하도록
    #    임시로 최대 진폭을 1로 맞춘다.
    scaled = y / peak

    # 4. 약 32ms 구간을 10ms 간격으로 검사한다.
    frame_length = max(2, round(sr * 0.032))
    hop_length = max(1, round(sr * 0.010))

    trimmed, _ = librosa.effects.trim(
        scaled,
        top_db=40,
        frame_length=frame_length,
        hop_length=hop_length,
    )

    # 5. 잘라 낸 결과도 유효한지 확인한다.
    if trimmed.size == 0:
        raise ValueError("No audio remains after trimming.")

    trimmed_peak = np.max(np.abs(trimmed))

    if trimmed_peak == 0.0:
        raise ValueError("Only silence remains after trimming.")

    # 6. 최종 결과의 최대 진폭을 1로 맞춘다.
    clean = trimmed / trimmed_peak

    return clean.astype(np.float32, copy=False)