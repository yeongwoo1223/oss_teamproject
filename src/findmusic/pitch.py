"""Pitch extraction: turn a waveform into a melody.

Owner: 반영석 (bahnys1104erica-create)
"""
from .constants import SAMPLE_RATE


def extract_melody(y, sr=SAMPLE_RATE):
    """Extract the sung melody as MIDI note numbers.

    Pitch is tracked with pYIN between ``FMIN_HZ`` and ``FMAX_HZ``, unvoiced
    frames are dropped, and the result is resampled to ``FRAME_RATE``.

    Args:
        y (numpy.ndarray): 1-D waveform from ``audio.preprocess``.
        sr (int): Sampling rate of ``y`` in Hz.

    Returns:
        numpy.ndarray: 1-D float array of MIDI note numbers (69.0 = A4),
        one value per frame at ``FRAME_RATE``, voiced frames only.

    Raises:
        ValueError: If no voiced frame is found.

    Examples:
        >>> melody = extract_melody(preprocess(load_audio("hum.wav")))
        >>> melody[:3]
        array([60.1, 60.0, 62.2])
    """
    raise NotImplementedError
