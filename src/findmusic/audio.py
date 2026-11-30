# 김기민 님 (오디오 전처리 과정)
from .constants import SAMPLE_RATE

def load_audio(path, sr=SAMPLE_RATE):
    """
    wav, mp3 파일의 오디오 파형을 1차원 오디오 파형으로 뽑아내는 함수 필요

    인자:
        path (str값, pathlib.Path): .wav나 .mp3 파일 경로
        sr (int값): 목표 샘플링 레이트(Hz)

    리턴값:
        numpy.ndarray: [-1.0, 1.0] 범위 1차원 float32의 파형 배열

    에러처리:
        FileNotFoundError: 경로 존재 안할 때
        ValueError: .wav나 .mp3가 아닐 때
    """
    raise NotImplementedError


def preprocess(y, sr=SAMPLE_RATE):
    """
    무음 구간 처리 및 진폭 1.0으로 정규화(전처리)

    인자:
        y (numpy.ndarray): load_audio에서 반환된 1차원 오디오 파형 배열
        sr (int): y의 샘플링 레이트(Hz)

    리턴값:
        numpy.ndarray: 전처리된 1차원 float32의 파형 배열

    에러처리:
        ValueError: y가 없거나 무음만 있을 때
    """
    raise NotImplementedError
