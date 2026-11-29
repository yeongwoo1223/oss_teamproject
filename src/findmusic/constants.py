"""Shared constants. Every module reads these values; change them only in a chore PR."""

SAMPLE_RATE = 16000
"""int: Sampling rate (Hz) of every waveform inside findmusic."""

FRAME_RATE = 10
"""int: Melody frames per second. Query and reference melodies both use this rate."""

FMIN_HZ = 65.0
"""float: Lowest pitch to track (C2), for pitch extraction."""

FMAX_HZ = 1047.0
"""float: Highest pitch to track (C6), for pitch extraction."""
