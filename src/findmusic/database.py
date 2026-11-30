"""Reference database: melodies of the songs we can find, built from MIDI.

Owner: 이호천 (js71607957)

On disk a database is a folder with two files:
``songs.json`` (list of {id, title, artist, url}) and
``melodies.npz`` (one array per song id).
"""


def build_reference(midi_path):
    """Read the melody track of a MIDI file as a reference melody.

    Args:
        midi_path (str | pathlib.Path): Path to a monophonic melody ``.mid`` file.

    Returns:
        numpy.ndarray: 1-D float array of MIDI note numbers at ``FRAME_RATE``,
        rests removed. Same format as ``pitch.extract_melody``.

    Raises:
        FileNotFoundError: If ``midi_path`` does not exist.
        ValueError: If the file has no notes.

    Examples:
        >>> build_reference("midi/twinkle.mid")[:4]
        array([60., 60., 60., 60.])
    """
    raise NotImplementedError


def save_database(songs, path):
    """Write songs to a database folder.

    Args:
        songs (list[dict]): Dicts with keys ``id``, ``title``, ``artist``,
            ``url`` and ``melody`` (numpy.ndarray).
        path (str | pathlib.Path): Folder to write. Created if missing.

    Returns:
        pathlib.Path: The folder that was written.

    Raises:
        ValueError: If two songs share the same ``id``.

    Examples:
        >>> save_database([{"id": "s1", "title": "T", "artist": "A", "url": "", "melody": m}], "db/")
        PosixPath('db')
    """
    raise NotImplementedError


def load_database(path):
    """Load a database folder written by ``save_database``.

    Args:
        path (str | pathlib.Path): Folder with ``songs.json`` and ``melodies.npz``.

    Returns:
        list[dict]: One dict per song with keys ``id``, ``title``, ``artist``,
        ``url`` and ``melody``.

    Raises:
        FileNotFoundError: If either file is missing.

    Examples:
        >>> len(load_database("db/"))
        48
    """
    raise NotImplementedError
