"""findmusic: find a song from a hummed melody."""
from .audio import load_audio, preprocess
from .core import find_song
from .database import build_reference, load_database, save_database
from .matching import match_score, normalize_melody, rank_songs
from .pitch import extract_melody

__all__ = [
    "load_audio",
    "preprocess",
    "extract_melody",
    "normalize_melody",
    "match_score",
    "rank_songs",
    "build_reference",
    "save_database",
    "load_database",
    "find_song",
]
