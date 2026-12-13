"""MIDI 파일의 모든 트랙을 출력해서 멜로디 트랙을 고를 수 있게 함.

build_reference는 기본으로 드럼이 아닌 트랙 중 음 높이 중앙값이 가장 높은 트랙을 고름.
그 트랙이 멜로디가 아니면 track=<번호 또는 이름>으로 지정함.

저장소 루트에서 실행:
    python scripts/list_tracks.py song.mid
"""

import sys

import numpy as np
import pretty_midi


def main():
    midi = pretty_midi.PrettyMIDI(sys.argv[1])
    for i, inst in enumerate(midi.instruments):
        pitches = [note.pitch for note in inst.notes]
        median = np.median(pitches) if pitches else "-"
        print(i, repr(inst.name), "drum" if inst.is_drum else "", len(pitches), "notes, median", median)


if __name__ == "__main__":
    main()