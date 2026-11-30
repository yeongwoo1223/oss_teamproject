# 반영석 님 (파형 to 멜로디)
from .constants import SAMPLE_RATE

def extract_melody(y, sr=SAMPLE_RATE):
    """
    부른 멜로디를 MIDI 음표 번호로 추출함
    FMIN_HZ(최저 hz), FMAX_HZ(최고 hz) 사이에서 알고리즘으로 음높이 추적하고 무성음(성대가 진동 안하는 소리) 프레임 제외한 뒤 FRAME_RATE로 리샘플링함

    인자:
        y (numpy.ndarray): audio.preprocess에서 반환된 1차원 오디오 파형 배열
        sr (int): y의 샘플링 레이트(Hz)

    리턴값:
        numpy.ndarray: MIDI 음표 번호로 구성된 1차원 float 배열, 유성음(성대 진동하는 소리)만 포함하고 기준 프레임당 하나의 값만 가짐.

    Raises:
        ValueError: 유성음 프레임을 못 찾는 경우
    """
    raise NotImplementedError
