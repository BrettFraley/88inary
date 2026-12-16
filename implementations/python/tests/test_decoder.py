import pytest

from eightyeightinary.audio import decode_samples, decode_wav, synthesize, write_wav


@pytest.mark.parametrize("symbols", [
    [24, 26, 0, 27, 26, 0, 27, 25],
    [0, 1, 2, 3, 11, 24, 48, 54, 87],
    [39, 40, 41, 42],
])
def test_decode_samples_round_trip(symbols):
    events = decode_samples(synthesize(symbols), 48_000)
    assert [event.symbol for event in events] == symbols


def test_decode_wav_round_trip(tmp_path):
    path = tmp_path / "round_trip.wav"
    symbols = [24, 26, 0, 27, 26, 0, 27, 25]
    write_wav(symbols, path)
    events = decode_wav(path)
    assert [event.symbol for event in events] == symbols
    assert all(event.source == "wav" for event in events)


def test_decoder_rejects_silence():
    with pytest.raises(ValueError, match="no detectable"):
        decode_samples([0] * 48_000, 48_000)
