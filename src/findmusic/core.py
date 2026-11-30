"""End-to-end search: one function that runs the whole pipeline.

Owner: 김영우 (yeongwoo1223)
"""
from .constants import SAMPLE_RATE


def find_song(path, database, top_k=3):
    """Find the songs that best match a hummed recording.

    Runs ``load_audio`` -> ``preprocess`` -> ``extract_melody`` -> ``rank_songs``.

    Args:
        path (str | pathlib.Path): Recording of the user humming (.wav or .mp3).
        database (list[dict]): Songs from ``database.load_database``.
        top_k (int): Number of results to return.

    Returns:
        list[dict]: Results from ``matching.rank_songs``, best match first.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        ValueError: If no melody can be extracted from the recording.

    Examples:
        >>> find_song("hum.wav", load_database("db/"), top_k=1)[0]["score"]
        92.4
    """
    raise NotImplementedError
