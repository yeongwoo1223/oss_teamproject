# 신희찬 님 (노래 매칭시켜주는 핵심 함수)
def normalize_melody(melody):
    """
    멜로디 중간값(median) 음높이가 0이 되도록 이동시킴

    인자:
        melody (Sequence[float]): 프레임당 하나의 값을 가지는 MIDI 음표 번호

    리턴값:
        numpy.ndarray: 중앙값이 0.0이 되도록 이동된 멜로디 배열

    에러처리:
        ValueError: melody가 비어있는 경우
    """
    raise NotImplementedError


def match_score(query, reference):
    """
    허밍된 일부분의 기준 멜로디의 특정 구간과 얼마나 일치하는지 점수를 매김.
    부분 시퀀스 DTW(Dynamic Time Warping)를 사용하므로, 쿼리가 기준 멜로디의 일부 구간만 일치해도 됨(키 차이도 이 함수에서 처리)

    인자:
        query (numpy.ndarray): pitch.extract_melody 에서 추출된 멜로디
        reference (numpy.ndarray): database.build_reference 에서 생성된 기준 멜로디

    리턴값:
        float: 0.0에서 100.0 사이 유사도 점수. 잘 없지만 완전히 동일하다면 100.0을 반환

    에러처리:
        ValueError: 두 멜로디 중 하나라도 비어있을 때
    """
    raise NotImplementedError


def rank_songs(query, database, top_k=3):
    """
    DB내의 모든 노래를 match_score 기준으로 순위 매김.

    인자:
        query (numpy.ndarray): pitch.extract_melody에서 추출된 멜로디
        database (list[dict]): database.load_database에서 불러온 노래 목록
        top_k (int): 반환할 상위 결과 개수

    리턴값:
        list[dict]: id, title, artist, url, score 키를 포함하는 최대 top_k개 딕셔너리 리스트(점수 높은 순)

    에러처리:
        ValueError: database가 비어있거나 top_k가 1미만
    """
    raise NotImplementedError
