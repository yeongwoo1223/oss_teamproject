"""Melody matching: compare a hummed melody with reference melodies.

Owner: 신희찬 (shinhchn)
"""


def normalize_melody(melody):
    """Shift a melody so that its median pitch becomes 0.

    Args:
        melody (Sequence[float]): MIDI note numbers, one per frame.

    Returns:
        numpy.ndarray: The melody shifted so that its median is 0.0.

    Raises:
        ValueError: If ``melody`` is empty.

    Examples:
        >>> normalize_melody([60, 62, 64]).tolist()
        [-2.0, 0.0, 2.0]
    """
    raise NotImplementedError


def match_score(query, reference):
    """Score how well a hummed fragment matches any part of a reference melody.

    Uses subsequence DTW, so the query may match only a section of the
    reference. Key differences are handled inside this function.

    Args:
        query (numpy.ndarray): Melody from ``pitch.extract_melody``.
        reference (numpy.ndarray): Melody from ``database.build_reference``.

    Returns:
        float: Similarity from 0.0 to 100.0. Identical melodies give 100.0.

    Raises:
        ValueError: If either melody is empty.

    Examples:
        >>> match_score(np.array([60., 62., 64.]), np.array([55., 60., 62., 64., 65.]))
        100.0
    """
    raise NotImplementedError


def rank_songs(query, database, top_k=3):
    """Rank every song in the database by ``match_score``.

    Args:
        query (numpy.ndarray): Melody from ``pitch.extract_melody``.
        database (list[dict]): Songs from ``database.load_database``.
        top_k (int): Number of results to return.

    Returns:
        list[dict]: Up to ``top_k`` dicts with keys ``id``, ``title``,
        ``artist``, ``url`` and ``score``, highest score first.

    Raises:
        ValueError: If ``database`` is empty or ``top_k`` < 1.

    Examples:
        >>> rank_songs(query, load_database("db/"), top_k=1)[0]["title"]
        'Twinkle Twinkle Little Star'
    """
    raise NotImplementedError
