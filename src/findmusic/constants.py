# findmusic 전체에서 같이 쓰는 기준값 (실제 녹음 테스트 결과로 조정)
SAMPLE_RATE = 16000
"""find music 내부 모든 오디오 파형에 적용시키는 샘플링 레이트(Hz, int)"""

FRAME_RATE = 10
"""초당 멜로디 프레임 수; 검색 멜로디, 기준 멜로디가 사용함(int)"""

FMIN_HZ = 65.0
"""pitch extraction 시에 사용할 최저 음높이(C2, float)"""

FMAX_HZ = 1047.0
"""pitch extraction 시에 사용할 최고 음높이(C6, float)"""

MIN_QUERY_FRAMES = 20
"""find_song이 검색을 진행하는 최소 멜로디 프레임 수(유성음 2초, int). 잡음만 있는 녹음은 16프레임 이하로 측정됨"""