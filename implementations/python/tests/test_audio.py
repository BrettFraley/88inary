import wave

import pytest

from eightyeightinary.audio import (
    frequency_for_symbol,
    synthesize,
    write_wav,
)


def test_frequency_mapping_endpoints():
    assert frequency_for_symbol(0) == pytest.approx(27.5)
    assert frequency_for_symbol(87) == pytest.approx(4186.009)


def test_frequency_mapping_rejects_invalid_symbol():
    with pytest.raises(ValueError):
        frequency_for_symbol(88)


def test_synthesize_creates_expected_number_of_samples():
    sample_rate = 8000
    pcm = synthesize(
        [39, 40],
        sample_rate=sample_rate,
        tone_duration=0.25,
        gap_duration=0.05,
    )
    assert len(pcm) == 2 * 2000 + 400


def test_synthesize_accepts_symbol_events():
    from eightyeightinary.events import SymbolEvent

    pcm = synthesize([SymbolEvent(39)], sample_rate=8000)
    assert len(pcm) == 8000 * 0.25


def test_write_wav_creates_mono_16_bit_file(tmp_path):
    destination = tmp_path / "test.wav"
    write_wav([39, 40], destination, sample_rate=8000)

    with wave.open(str(destination), "rb") as audio:
        assert audio.getnchannels() == 1
        assert audio.getsampwidth() == 2
        assert audio.getframerate() == 8000
        assert audio.getnframes() > 0
