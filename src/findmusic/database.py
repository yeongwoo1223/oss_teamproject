# 이호천 님 (DB 밑바탕)
import json
import numbers
from pathlib import Path

import numpy as np
import pretty_midi

from .constants import FRAME_RATE

SONG_KEYS = ("id", "title", "artist", "url")


def build_reference(midi_path, track=None):
    """
    MIDI 파일의 멜로디를 기준 멜로디로 읽어옴

    인자:
        midi_path (str값, pathlib.Path): 멜로디가 들어 있는 MIDI(.mid) 파일 경로
        track (int, str, None): 멜로디로 쓸 트랙. 정수면 midi.instruments 순서(0부터, 음수는 안 됨), 문자열이면 트랙 이름.
            None이면 드럼을 뺀 트랙 중 음 높이 중앙값이 가장 높은 트랙을 고름(보통 멜로디 트랙)

    리턴값:
        numpy.ndarray: FRAME_RATE 간격으로 추출된 쉼표가 제거되어 있는 MIDI 음표 번호의 1차원 float.
            같은 시각에 여러 음이 울리면 가장 높은 음을 씀

    에러처리:
        FileNotFoundError: midi_path 없을 때
        ValueError: MIDI 파일을 읽을 수 없을 때, 음표가 없을 때,
            track이 음수이거나 해당하는 트랙이 없거나 드럼 또는 빈 트랙일 때
    """
    midi_path = Path(midi_path)

    if not midi_path.is_file():
        raise FileNotFoundError(f"MIDI file not found: {midi_path}")

    try:
        midi = pretty_midi.PrettyMIDI(str(midi_path))
    except Exception as exc:
        raise ValueError(f"Could not read MIDI file: {midi_path}") from exc

    if track is None:
        tracks = [
            inst for inst in midi.instruments
            if not inst.is_drum and inst.notes
        ]
        if not tracks:
            raise ValueError(f"No notes in MIDI file: {midi_path}")
        melody_track = max(
            tracks, key=lambda inst: np.median([note.pitch for note in inst.notes])
        )
    else:
        melody_track = _select_track(midi, track, midi_path)

    times = np.arange(
        int(midi.get_end_time() * FRAME_RATE)
    ) / FRAME_RATE

    melody = []

    for t in times:
        sounding = [
            note.pitch for note in melody_track.notes
            if note.start <= t < note.end
        ]

        if sounding:
            melody.append(max(sounding))

    return np.asarray(melody, dtype=float)


def _select_track(midi, track, midi_path):
    # track 인자(번호 또는 이름)에 해당하는 트랙을 찾음
    if isinstance(track, str):
        named = [inst for inst in midi.instruments if inst.name == track]
        if not named:
            raise ValueError(f"No track named {track!r} in {midi_path}")
        selected = named[0]
    else:
        if isinstance(track, numbers.Integral) and track < 0:
            raise ValueError(f"Track number must be 0 or greater: {track}")
        try:
            selected = midi.instruments[track]
        except (IndexError, TypeError) as exc:
            raise ValueError(f"No track {track!r} in {midi_path}") from exc

    if selected.is_drum or not selected.notes:
        raise ValueError(f"Track {track!r} in {midi_path} is a drum track or has no notes")

    return selected


def _check_songs(songs):
    # 곡 목록을 검사함 (save_database는 파일을 쓰기 전에, load_database는 불러온 뒤에 씀)
    if not songs:
        raise ValueError("songs must not be empty")

    seen = set()

    for i, song in enumerate(songs):
        if not isinstance(song, dict):
            raise ValueError(f"song {i} must be a dict")

        missing = [key for key in SONG_KEYS + ("melody",) if key not in song]
        if missing:
            raise ValueError(f"song {i} is missing keys: {missing}")

        song_id = song["id"]
        if not isinstance(song_id, str) or not song_id:
            raise ValueError(f"song {i}: id must be a non-empty string")
        if song_id == "file":
            raise ValueError('song id "file" cannot be used (argument name of np.savez_compressed)')
        if song_id in seen:
            raise ValueError(f"Duplicate song id: {song_id}")
        seen.add(song_id)

        melody = np.asarray(song["melody"], dtype=float)
        if melody.ndim != 1 or melody.size == 0 or not np.isfinite(melody).all():
            raise ValueError(f"song {song_id}: melody must be a non-empty 1-D array of finite numbers")


def save_database(songs, path):
    """
    노래 데이터를 DB 폴더에 저장함

    인자:
        songs (list[dict]): id, title, artist, url, melody 키를 포함하는 딕셔너리 리스트
        path (str값, pathlib.Path): 데이터 저장하는 폴더 경로, 폴더가 없으면 생성

    리턴값:
        pathlib.Path: 데이터가 저장된 폴더 경로

    에러처리:
        ValueError: songs가 비었을 때, 키가 빠졌을 때, id가 겹치거나 빈 문자열·"file"·문자열이 아닐 때,
            melody가 비었거나 1차원 숫자 배열이 아닐 때 (오류가 나면 폴더와 파일을 만들지 않음)
    """
    songs = list(songs)
    _check_songs(songs)

    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)

    metadata = []
    melodies = {}

    for song in songs:
        metadata.append({key: song[key] for key in SONG_KEYS})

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
        ValueError: songs.json이 곡 목록이 아니거나, 곡 항목이 딕셔너리가 아니거나 키가 빠졌을 때,
            melodies.npz에 없는 곡이 있을 때, id가 겹치거나 멜로디가 비었을 때 (save_database와 같은 검사)
    """
    path = Path(path)

    songs_path = path / "songs.json"
    melodies_path = path / "melodies.npz"

    if not songs_path.is_file():
        raise FileNotFoundError(f"Database file not found: {songs_path}")

    if not melodies_path.is_file():
        raise FileNotFoundError(f"Database file not found: {melodies_path}")

    with open(songs_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    if not isinstance(metadata, list):
        raise ValueError(f"{songs_path} must contain a list of songs")

    for i, song in enumerate(metadata):
        if not isinstance(song, dict):
            raise ValueError(f"{songs_path}: song {i} must be an object")
        missing = [key for key in SONG_KEYS if key not in song]
        if missing:
            raise ValueError(f"{songs_path}: song {i} is missing keys: {missing}")

    songs = []

    with np.load(melodies_path, allow_pickle=False) as data:
        missing = [song["id"] for song in metadata if song["id"] not in data.files]
        if missing:
            raise ValueError(f"{melodies_path} has no melody for: {missing}")

        for song in metadata:
            songs.append({
                **{key: song[key] for key in SONG_KEYS},
                "melody": data[song["id"]].copy(),
            })

    _check_songs(songs)
    return songs