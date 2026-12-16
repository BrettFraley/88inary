"""Small standard-library 88inary tone generator with optional device I/O."""

from array import array
import math
from pathlib import Path
import wave

from .events import SymbolEvent


DEFAULT_SAMPLE_RATE = 48_000
DEFAULT_TONE_DURATION = 0.25
DEFAULT_GAP_DURATION = 0.05
DEFAULT_AMPLITUDE = 0.25
MIDI_A0 = 21


def frequency_for_symbol(symbol: int) -> float:
    """Return the equal-tempered frequency for canonical symbol ID 0..87."""
    if isinstance(symbol, bool) or not isinstance(symbol, int):
        raise TypeError("symbol must be an integer")
    if not 0 <= symbol <= 87:
        raise ValueError("symbol must be in the range 0..87")
    midi_note = MIDI_A0 + symbol
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))


def _symbol_id(item: int | SymbolEvent) -> int:
    if isinstance(item, SymbolEvent):
        return item.symbol
    if isinstance(item, bool) or not isinstance(item, int):
        raise TypeError("audio input must contain symbol IDs or SymbolEvent instances")
    if not 0 <= item <= 87:
        raise ValueError("symbol must be in the range 0..87")
    return item


def synthesize(
    events,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    tone_duration: float = DEFAULT_TONE_DURATION,
    gap_duration: float = DEFAULT_GAP_DURATION,
    amplitude: float = DEFAULT_AMPLITUDE,
) -> array:
    """Render symbols as mono signed 16-bit PCM samples."""
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if tone_duration <= 0:
        raise ValueError("tone_duration must be positive")
    if gap_duration < 0:
        raise ValueError("gap_duration cannot be negative")
    if not 0.0 < amplitude <= 1.0:
        raise ValueError("amplitude must be greater than 0 and at most 1")

    pcm = array("h")
    tone_frames = round(sample_rate * tone_duration)
    gap_frames = round(sample_rate * gap_duration)
    fade_frames = min(round(sample_rate * 0.005), tone_frames // 2)
    peak = int(32767 * amplitude)

    symbols = [_symbol_id(item) for item in events]
    for event_index, symbol in enumerate(symbols):
        frequency = frequency_for_symbol(symbol)
        for frame in range(tone_frames):
            envelope = 1.0
            if fade_frames:
                if frame < fade_frames:
                    envelope = frame / fade_frames
                elif frame >= tone_frames - fade_frames:
                    envelope = (tone_frames - 1 - frame) / fade_frames
            phase = 2.0 * math.pi * frequency * frame / sample_rate
            sample = int(peak * envelope * math.sin(phase))
            pcm.append(sample)
        if event_index != len(symbols) - 1:
            pcm.extend([0] * gap_frames)

    return pcm


def write_wav(
    events,
    path: str | Path,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    tone_duration: float = DEFAULT_TONE_DURATION,
    gap_duration: float = DEFAULT_GAP_DURATION,
    amplitude: float = DEFAULT_AMPLITUDE,
) -> Path:
    """Write a mono, 16-bit PCM WAV file and return its path."""
    pcm = synthesize(
        events,
        sample_rate=sample_rate,
        tone_duration=tone_duration,
        gap_duration=gap_duration,
        amplitude=amplitude,
    )
    destination = Path(path)
    with wave.open(str(destination), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm.tobytes())
    return destination


def _device_modules():
    try:
        import numpy
        import sounddevice
    except ImportError as exc:
        raise RuntimeError(
            'Device audio requires the optional dependencies: '
            'python -m pip install -e ".[audio]"'
        ) from exc
    return numpy, sounddevice


def play(
    events,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    tone_duration: float = DEFAULT_TONE_DURATION,
    gap_duration: float = DEFAULT_GAP_DURATION,
    amplitude: float = DEFAULT_AMPLITUDE,
) -> None:
    """Play a sequence of symbols through the default audio output device."""
    numpy, sounddevice = _device_modules()
    pcm = synthesize(
        events,
        sample_rate=sample_rate,
        tone_duration=tone_duration,
        gap_duration=gap_duration,
        amplitude=amplitude,
    )
    samples = numpy.frombuffer(pcm.tobytes(), dtype=numpy.int16)
    sounddevice.play(samples, samplerate=sample_rate)
    sounddevice.wait()


def listen(
    seconds: float,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    channels: int = 1,
) -> bytes:
    """Record raw signed 16-bit PCM from the default input device.

    This captures audio only. Acoustic symbol recognition is a separate
    transport stage and is intentionally not guessed by this function.
    """
    if seconds <= 0:
        raise ValueError("seconds must be positive")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if channels not in (1, 2):
        raise ValueError("channels must be 1 or 2")

    numpy, sounddevice = _device_modules()
    frames = round(seconds * sample_rate)
    recording = sounddevice.rec(
        frames,
        samplerate=sample_rate,
        channels=channels,
        dtype="int16",
    )
    sounddevice.wait()
    return numpy.asarray(recording, dtype=numpy.int16).tobytes()
