# 김영우 님 (전체 사용하는 함수)
from .constants import SAMPLE_RATE

def find_song(path, database, top_k=3):
    """
    녹음과 가장 일치하는 노래를 찾아줌
    load_audio -> preprocess -> extract_melody -> rank_songs 순서로 실행시킴

    인자:
        path (str값, pathlib.Path): 사용자 녹음 파일 경로
        database (list[dict]): database.load_database에서 불러온 노래 목록
        top_k (int): 반환하게 될 상위 결과의 개수

    리턴값:
        list[dict]: matching.rank_songs의 결과 리스트(일치도 높은 순 정렬)

    에러 처리:
        FileNotFoundError: path에 해당 파일 없을 때
        ValueError: 녹음 파일에서 멜로디를 찾을 수 없을 때
    """
    raise NotImplementedError
