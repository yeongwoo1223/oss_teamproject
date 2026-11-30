#다 같이 하면서 조정해봐야할 거
SAMPLE_RATE = 16000
"""find music 내부 모든 오디오 파형에 적용시키는 샘플링 레이트(Hz, int)"""

FRAME_RATE = 10
"""초당 멜로디 프레임 수; 검색 멜로디, 기준 멜로디가 사용함(int)"""

FMIN_HZ = 65.0
"""pitch extraction 시에 사용할 최저 음높이(C2, float)"""

FMAX_HZ = 1047.0
"""pitch extraction 시에 사용할 최고 음높이(C6, float)"""
