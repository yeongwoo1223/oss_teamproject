"""실제 녹음 파일을 곡 DB에서 검색해 정답률을 채점함.

정답을 알 수 있도록 녹음 파일 이름을 "<곡 id>_<아무 이름>.wav"(또는 .mp3)로 지음
(예: "twinkle_yeongwoo_1.wav"). 녹음 파일은 각자 컴퓨터에만 두고 커밋하지 말기!!

저장소 루트에서 실행:
    python scripts/live_test.py recordings/
    python scripts/live_test.py recordings/ --db path/to/db --top-k 5
"""

import argparse
import time
from pathlib import Path

import findmusic
from findmusic import find_song, load_database

SAMPLE_DB = Path(findmusic.__file__).parent / "data" / "sample_db"


def answer_of(path, song_ids):
    # 파일 이름에서 가장 긴 일치 id를 정답으로 봄 (old_macdonald_kim.wav -> old_macdonald)
    matches = [song_id for song_id in song_ids if path.stem.startswith(song_id + "_") or path.stem == song_id]
    return max(matches, key=len) if matches else None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help=".wav / .mp3 녹음 파일이 있는 폴더")
    parser.add_argument("--db", type=Path, default=SAMPLE_DB, help="DB 폴더 (기본값: 샘플 DB)")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()

    database = load_database(args.db)
    song_ids = [song["id"] for song in database]
    files = sorted(p for p in args.folder.iterdir() if p.suffix.lower() in {".wav", ".mp3"})

    top1 = topk = scored = 0
    for path in files:
        answer = answer_of(path, song_ids)
        start = time.perf_counter()
        try:
            results = find_song(path, database, top_k=args.top_k)
        except ValueError as exc:
            print(f"{path.name:40s} ERROR {exc}")
            continue
        seconds = time.perf_counter() - start
        ranked = [r["id"] for r in results]
        best = results[0]
        mark = ""
        if answer:
            scored += 1
            top1 += ranked[0] == answer
            topk += answer in ranked
            mark = "O" if ranked[0] == answer else ("top-k" if answer in ranked else "X")
        print(f"{path.name:40s} {mark:5s} 1st {best['id']} {best['score']:5.1f}  "
              f"all {[(r['id'], round(r['score'], 1)) for r in results]}  {seconds:.2f}s")

    if scored:
        print(f"\ntop-1 {top1}/{scored} ({100 * top1 / scored:.0f}%), "
              f"top-{args.top_k} {topk}/{scored} ({100 * topk / scored:.0f}%)")
    else:
        print("\nno file name matched a song id; name files like <song id>_<name>.wav")


if __name__ == "__main__":
    main()