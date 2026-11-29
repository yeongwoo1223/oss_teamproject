import findmusic
from findmusic.constants import FRAME_RATE, SAMPLE_RATE


def test_public_api_is_exported():
    for name in findmusic.__all__:
        assert callable(getattr(findmusic, name))


def test_constants_are_positive():
    assert SAMPLE_RATE > 0 and FRAME_RATE > 0


def test_fixture_writes_wav(make_hum_wav):
    path = make_hum_wav([60, 62, 64])
    assert path.exists() and path.suffix == ".wav"
