"""Standard-library 88inary tone generation and offline WAV decoding."""
from array import array
import math
from pathlib import Path
import struct
import wave

from .events import SymbolEvent

DEFAULT_SAMPLE_RATE = 48_000
DEFAULT_TONE_DURATION = 0.25
DEFAULT_GAP_DURATION = 0.05
DEFAULT_AMPLITUDE = 0.25
MIDI_A0 = 21
SYMBOL_COUNT = 88


def frequency_for_symbol(symbol: int) -> float:
    if isinstance(symbol, bool) or not isinstance(symbol, int):
        raise TypeError("symbol must be an integer")
    if not 0 <= symbol < SYMBOL_COUNT:
        raise ValueError("symbol must be in the range 0..87")
    return 440.0 * (2.0 ** ((MIDI_A0 + symbol - 69) / 12.0))


def _symbol_id(item: int | SymbolEvent) -> int:
    if isinstance(item, SymbolEvent):
        return item.symbol
    if isinstance(item, bool) or not isinstance(item, int):
        raise TypeError("audio input must contain symbol IDs or SymbolEvent instances")
    if not 0 <= item < SYMBOL_COUNT:
        raise ValueError("symbol must be in the range 0..87")
    return item


def synthesize(events, *, sample_rate=DEFAULT_SAMPLE_RATE,
               tone_duration=DEFAULT_TONE_DURATION,
               gap_duration=DEFAULT_GAP_DURATION,
               amplitude=DEFAULT_AMPLITUDE) -> array:
    if sample_rate <= 0 or tone_duration <= 0 or gap_duration < 0:
        raise ValueError("invalid sample rate or tone/gap duration")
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
            pcm.append(int(peak * envelope * math.sin(2 * math.pi * frequency * frame / sample_rate)))
        if event_index != len(symbols) - 1:
            pcm.extend([0] * gap_frames)
    return pcm


def write_wav(events, path, *, sample_rate=DEFAULT_SAMPLE_RATE,
              tone_duration=DEFAULT_TONE_DURATION,
              gap_duration=DEFAULT_GAP_DURATION,
              amplitude=DEFAULT_AMPLITUDE) -> Path:
    pcm = synthesize(events, sample_rate=sample_rate, tone_duration=tone_duration,
                     gap_duration=gap_duration, amplitude=amplitude)
    destination = Path(path)
    with wave.open(str(destination), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes(pcm.tobytes())
    return destination


def _goertzel_power(samples: list[float], sample_rate: int, frequency: float) -> float:
    omega = 2.0 * math.pi * frequency / sample_rate
    coefficient = 2.0 * math.cos(omega)
    previous = previous_previous = 0.0
    for sample in samples:
        current = sample + coefficient * previous - previous_previous
        previous_previous, previous = previous, current
    return max(0.0, previous**2 + previous_previous**2
               - coefficient * previous * previous_previous)


def _active_regions(samples: list[int], sample_rate: int, *,
                    window_seconds=0.01, threshold_ratio=0.03,
                    bridge_seconds=0.015) -> list[tuple[int, int]]:
    window_size = max(1, round(sample_rate * window_seconds))
    rms = []
    for start in range(0, len(samples), window_size):
        chunk = samples[start:start + window_size]
        if chunk:
            rms.append(math.sqrt(sum(v * v for v in chunk) / len(chunk)))
    peak = max(rms, default=0.0)
    if peak < 20:
        raise ValueError("WAV contains no detectable audio signal")
    threshold = max(20.0, peak * threshold_ratio)
    active = [value >= threshold for value in rms]
    bridge = round(bridge_seconds / window_seconds)
    regions = []
    start_window = last_active = None
    for index, enabled in enumerate(active):
        if enabled:
            if start_window is None:
                start_window = index
            last_active = index
        elif start_window is not None and last_active is not None:
            if index - last_active > bridge:
                regions.append((start_window * window_size, (last_active + 1) * window_size))
                start_window = last_active = None
    if start_window is not None and last_active is not None:
        regions.append((start_window * window_size, min(len(samples), (last_active + 1) * window_size)))
    minimum = round(sample_rate * 0.05)
    return [(a, b) for a, b in regions if b - a >= minimum]


def decode_samples(samples, sample_rate: int, *, threshold_ratio=0.03,
                   min_tone_duration=0.05) -> list[SymbolEvent]:
    """Decode separated pure-note tone regions; intended for clean generated WAVs."""
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if not 0.0 < threshold_ratio < 1.0 or min_tone_duration <= 0:
        raise ValueError("invalid decoder threshold or minimum tone duration")
    mono = [int(value) for value in samples]
    regions = _active_regions(mono, sample_rate, threshold_ratio=threshold_ratio)
    minimum = round(sample_rate * min_tone_duration)
    events = []
    for start, end in regions:
        if end - start < minimum:
            continue
        segment = mono[start:end]
        if max((abs(v) for v in segment), default=0) < 20:
            continue
        trim = max(1, round(sample_rate * 0.008))
        if len(segment) > 2 * trim:
            segment = segment[trim:-trim]
        centered = [float(v) for v in segment]
        mean = sum(centered) / len(centered)
        centered = [v - mean for v in centered]
        powers = [_goertzel_power(centered, sample_rate, frequency_for_symbol(s))
                  for s in range(SYMBOL_COUNT)]
        symbol = max(range(SYMBOL_COUNT), key=powers.__getitem__)
        events.append(SymbolEvent(symbol, start / sample_rate,
                                   (end - start) / sample_rate, source="wav"))
    if not events:
        raise ValueError("WAV contains no decodable 88inary tone events")
    return events


def decode_wav(path, *, threshold_ratio=0.03, min_tone_duration=0.05) -> list[SymbolEvent]:
    """Decode mono or stereo, uncompressed, 16-bit PCM WAV into symbol events."""
    with wave.open(str(path), "rb") as source:
        if source.getcomptype() != "NONE":
            raise ValueError("only uncompressed PCM WAV files are supported")
        channels, width = source.getnchannels(), source.getsampwidth()
        rate, count = source.getframerate(), source.getnframes()
        if channels not in (1, 2):
            raise ValueError("WAV must have one or two channels")
        if width != 2:
            raise ValueError("WAV must contain 16-bit PCM samples")
        raw = source.readframes(count)
    values = [item[0] for item in struct.iter_unpack("<h", raw)]
    if channels == 2:
        values = [(values[i] + values[i + 1]) // 2 for i in range(0, len(values), 2)]
    return decode_samples(values, rate, threshold_ratio=threshold_ratio,
                          min_tone_duration=min_tone_duration)


def _device_modules():
    try:
        import numpy
        import sounddevice
    except ImportError as exc:
        raise RuntimeError('Device audio requires: python -m pip install -e ".[audio]"') from exc
    return numpy, sounddevice


def play(events, *, sample_rate=DEFAULT_SAMPLE_RATE,
         tone_duration=DEFAULT_TONE_DURATION, gap_duration=DEFAULT_GAP_DURATION,
         amplitude=DEFAULT_AMPLITUDE) -> None:
    numpy, sounddevice = _device_modules()
    pcm = synthesize(events, sample_rate=sample_rate, tone_duration=tone_duration,
                     gap_duration=gap_duration, amplitude=amplitude)
    sounddevice.play(numpy.frombuffer(pcm.tobytes(), dtype=numpy.int16), samplerate=sample_rate)
    sounddevice.wait()


def listen(seconds: float, *, sample_rate=DEFAULT_SAMPLE_RATE, channels=1) -> bytes:
    if seconds <= 0 or sample_rate <= 0 or channels not in (1, 2):
        raise ValueError("invalid recording duration, sample rate, or channel count")
    numpy, sounddevice = _device_modules()
    recording = sounddevice.rec(round(seconds * sample_rate), samplerate=sample_rate,
                                channels=channels, dtype="int16")
    sounddevice.wait()
    return numpy.asarray(recording, dtype=numpy.int16).tobytes()
