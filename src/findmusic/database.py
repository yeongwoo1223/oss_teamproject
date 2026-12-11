
import json
from pathlib import Path

import numpy as np
import pretty_midi

from .constants import FRAME_RATE


def build_reference(midi_path):
    """
    MIDI 파일의 멜로디를 기준 멜로디로 읽어옴

    인자:
        midi_path (str값, pathlib.Path): 단선율 멜로디(.mid) 파일 경로

    리턴값:
        numpy.ndarray: FRAME_RATE 간격으로 추출된 쉼표가 제거되어 있는 MIDI 음표 번호의 1차원 float.

    에러처리:
        FileNotFoundError: midi_path 없을 때
        ValueError: 파일에 음표 데이터가 없을 때
    """
    midi_path = Path(midi_path)

    if not midi_path.exists():
        raise FileNotFoundError(midi_path)

    midi = pretty_midi.PrettyMIDI(str(midi_path))

    tracks = [
        inst for inst in midi.instruments
        if not inst.is_drum and inst.notes
    ]

    if not tracks:
        raise ValueError("MIDI file has no notes")

    track = max(tracks, key=lambda inst: len(inst.notes))

    times = np.arange(
        int(midi.get_end_time() * FRAME_RATE)
    ) / FRAME_RATE

    melody = []

    for t in times:
        sounding = [
            note.pitch for note in track.notes
            if note.start <= t < note.end
        ]

        if sounding:
            melody.append(max(sounding))

    return np.asarray(melody, dtype=float)


def save_database(songs, path):
    """
    노래 데이터를 DB 폴더에 저장함

    인자:
        songs (list[dict]): id, title, artist, url, melody 키를 포함하는 딕셔너리 리스트
        path (str값, pathlib.Path): 데이터 저장하는 폴더 경로, 폴더가 없으면 생성

    리턴값:
        pathlib.Path: 데이터가 저장된 폴더 경로

    에러처리:
        ValueError: 두 개 이상의 노래가 같은 id일 때
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)

    ids = [song["id"] for song in songs]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate song IDs")

    metadata = []
    melodies = {}

    for song in songs:
        metadata.append({
            "id": song["id"],
            "title": song["title"],
            "artist": song["artist"],
            "url": song["url"],
        })

        melodies[song["id"]] = np.asarray(
            song["melody"], dtype=float
        )

    with open(path / "songs.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    np.savez_compressed(
        path / "melodies.npz",
        **melodies
    )

    return path


def load_database(path):
    """
    save_database로 저장된 데이터베이스 폴더를 불러옴

    인자:
        path (str값, pathlib.Path): songs.json 및 melodies.npz 파일이 있는 경로

    리턴값:
        list[dict]: id, title, artist, url, melody 키를 포함하는 노래별 딕셔너리 리스트

    에러처리:
        FileNotFoundError: 두 파일 중 하나라도 누락되었을 때
    """
    path = Path(path)

    songs_path = path / "songs.json"
    melodies_path = path / "melodies.npz"

    if not songs_path.exists():
        raise FileNotFoundError(songs_path)

    if not melodies_path.exists():
        raise FileNotFoundError(melodies_path)

    with open(songs_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    songs = []

    with np.load(melodies_path, allow_pickle=False) as data:
        for song in metadata:
            songs.append({
                "id": song["id"],
                "title": song["title"],
                "artist": song["artist"],
                "url": song["url"],
                "melody": data[song["id"]].copy(),
            })

    return songs
