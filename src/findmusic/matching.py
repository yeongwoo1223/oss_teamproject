# 신희찬 님 (노래 매칭시켜주는 핵심 함수)
import numbers

import librosa
import numpy as np

# 평균 3반음 이상 틀리면 0점. 실제 녹음으로 나중에 조정
MAX_COST = 3.0

# 키 스캔 범위 (한 옥타브 위아래)
KEY_SHIFTS = range(-12, 13)

# DTW가 음을 늘이거나 줄일 때(대각선이 아닌 이동) 더하는 비용.
# 0이면 리듬을 완전히 무시해서 짧은 허밍에서 음 순서만 비슷한 곡과 동점이 남.
# 샘플 5곡 8음 구간: 0 -> 정답 27/32(동점 5), 0.05 -> 32/32. 2배 느리게 불러도 99점 이상 유지
STEP_PENALTY = 0.05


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
    notes = np.asarray(melody, dtype=float)
    if notes.size == 0:
        raise ValueError("melody가 비어있음")
    return notes - np.median(notes)


def _dtw_cost(q, r, offset, backtrack=True):
    # r을 offset만큼 올린 뒤 q와 DTW로 맞췄을 때 프레임당 평균 음 차이
    # 허밍이 원곡보다 길면 부분 매칭이 안 돼서 전체 DTW로 계산
    # 경로(wp)가 필요 없을 때는 backtrack=False로 계산 시간을 줄임
    subseq = len(q) <= len(r)
    C = np.abs(q[:, None] - (r + offset)[None, :])
    result = librosa.sequence.dtw(
        C=C,
        subseq=subseq,
        backtrack=backtrack,
        weights_add=np.array([0.0, STEP_PENALTY, STEP_PENALTY]),
    )
    D, wp = result if backtrack else (result, None)
    total = D[-1].min() if subseq else D[-1, -1]
    return total / len(q), wp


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
    q = normalize_melody(query)
    r = normalize_melody(reference)

    # 일부 구간만 부르면 중앙값이 곡 전체랑 달라서 키를 한 칸씩 옮겨보면서 제일 잘 맞는 키 찾기
    cost, key = min((_dtw_cost(q, r, k, backtrack=False)[0], k) for k in KEY_SHIFTS)

    # 반음 사이로 부른 경우(예: +5.3) 맞춰진 경로에서 실제 차이로 한 번 더 보정
    _, wp = _dtw_cost(q, r, key)
    offset = key + float(np.median(q[wp[:, 0]] - (r[wp[:, 1]] + key)))
    cost = min(cost, _dtw_cost(q, r, offset, backtrack=False)[0])

    return float(100.0 * max(0.0, 1.0 - cost / MAX_COST))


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
        ValueError: database가 비어있거나 top_k가 1 이상의 정수가 아닐 때
    """
    if not database:
        raise ValueError("database가 비어있음")
    if isinstance(top_k, bool) or not isinstance(top_k, numbers.Integral) or top_k < 1:
        raise ValueError("top_k는 1 이상의 정수여야 함")

    results = []
    for song in database:
        results.append({
            "id": song["id"],
            "title": song["title"],
            "artist": song["artist"],
            "url": song["url"],
            "score": match_score(query, song["melody"]),
        })

    # 점수 높은 순, 점수가 같으면 DB에 들어있는 순서 유지
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]