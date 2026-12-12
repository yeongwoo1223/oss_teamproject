# 김영우 님 (전체 사용하는 함수)
from pathlib import Path

from .audio import load_audio, preprocess
from .constants import FRAME_RATE, MIN_QUERY_FRAMES, SAMPLE_RATE
from .database import load_database
from .matching import rank_songs
from .pitch import extract_melody


def find_song(path, database, top_k=3):
    """
    녹음과 가장 일치하는 노래를 찾아줌
    load_audio -> preprocess -> extract_melody -> rank_songs 순서로 실행시킴

    인자:
        path (str값, pathlib.Path): 사용자 녹음 파일 경로
        database (list[dict], str값, pathlib.Path): database.load_database에서 불러온 노래 목록,
            또는 save_database로 저장한 DB 폴더 경로(경로면 load_database로 불러옴)
        top_k (int): 반환하게 될 상위 결과의 개수

    리턴값:
        list[dict]: matching.rank_songs의 결과 리스트(일치도 높은 순 정렬)

    에러처리:
        FileNotFoundError: path에 해당 파일이 없거나 DB 폴더에 파일이 없을 때
        ValueError: 녹음 파일에서 멜로디를 찾을 수 없을 때,
            멜로디가 MIN_QUERY_FRAMES보다 짧을 때(잡음만 있거나 너무 짧게 부른 경우)
    """
    if isinstance(database, (str, Path)):
        database = load_database(database)

    y = load_audio(path, sr=SAMPLE_RATE)
    y = preprocess(y, sr=SAMPLE_RATE)
    melody = extract_melody(y, sr=SAMPLE_RATE)

    if len(melody) < MIN_QUERY_FRAMES:
        raise ValueError(
            f"Melody is too short: {len(melody)} frames found, "
            f"at least {MIN_QUERY_FRAMES} ({MIN_QUERY_FRAMES / FRAME_RATE:.0f} s of humming) needed."
        )

    return rank_songs(melody, database, top_k=top_k)