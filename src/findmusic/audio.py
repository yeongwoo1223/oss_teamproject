"""Audio input: read a recording and clean it before pitch extraction.

Owner: 김기민 (knsino0471)
"""
from .constants import SAMPLE_RATE


def load_audio(path, sr=SAMPLE_RATE):
    """Read a WAV or MP3 file as a mono waveform.

    Args:
        path (str | pathlib.Path): Path to a ``.wav`` or ``.mp3`` file.
        sr (int): Target sampling rate in Hz. Defaults to ``SAMPLE_RATE``.

    Returns:
        numpy.ndarray: 1-D float32 waveform in [-1.0, 1.0], resampled to ``sr``.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        ValueError: If the file extension is not ``.wav`` or ``.mp3``.

    Examples:
        >>> y = load_audio("hum.wav")
        >>> y.ndim
        1
    """
    raise NotImplementedError


def preprocess(y, sr=SAMPLE_RATE):
    """Trim leading and trailing silence and normalize the peak to 1.0.

    Args:
        y (numpy.ndarray): 1-D waveform from ``load_audio``.
        sr (int): Sampling rate of ``y`` in Hz.

    Returns:
        numpy.ndarray: The cleaned 1-D float32 waveform.

    Raises:
        ValueError: If ``y`` is empty or contains only silence.

    Examples:
        >>> clean = preprocess(load_audio("hum.wav"))
        >>> float(abs(clean).max())
        1.0
    """
    raise NotImplementedError
