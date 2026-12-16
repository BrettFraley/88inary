"""Dependency-free Standard MIDI File (SMF) Type 0 interchange.

The v0.1 profile uses one track, one channel, piano pitches MIDI 21..108,
and sequential note events. Tempo and note timing are preserved on import.
"""
from __future__ import annotations

import struct
from pathlib import Path
from typing import Iterable

from .events import SymbolEvent

_MIN_NOTE = 21
_MAX_NOTE = 108
_DEFAULT_TEMPO = 500_000  # microseconds per quarter note: 120 BPM
_DEFAULT_PPQ = 480


class MidiError(ValueError):
    """Raised when a MIDI file is malformed or outside the supported profile."""


def midi_note_for_symbol(symbol: int) -> int:
    if not isinstance(symbol, int) or isinstance(symbol, bool) or not 0 <= symbol <= 87:
        raise ValueError("symbol must be an integer in the range 0..87")
    return _MIN_NOTE + symbol


def symbol_for_midi_note(note: int) -> int:
    if not isinstance(note, int) or isinstance(note, bool) or not _MIN_NOTE <= note <= _MAX_NOTE:
        raise ValueError("MIDI note must be in the range 21..108")
    return note - _MIN_NOTE


def _vlq(value: int) -> bytes:
    if value < 0 or value > 0x0FFFFFFF:
        raise ValueError("MIDI delta time is outside the variable-length quantity range")
    buffer = value & 0x7F
    value >>= 7
    while value:
        buffer <<= 8
        buffer |= (value & 0x7F) | 0x80
        value >>= 7
    out = bytearray()
    while True:
        out.append(buffer & 0xFF)
        if buffer & 0x80:
            buffer >>= 8
        else:
            break
    return bytes(out)


def _read_vlq(data: bytes, offset: int) -> tuple[int, int]:
    value = 0
    for _ in range(4):
        if offset >= len(data):
            raise MidiError("truncated MIDI variable-length quantity")
        byte = data[offset]
        offset += 1
        value = (value << 7) | (byte & 0x7F)
        if not byte & 0x80:
            return value, offset
    raise MidiError("MIDI variable-length quantity exceeds four bytes")


def write_midi(
    events: Iterable[int | SymbolEvent],
    path: str | Path,
    *,
    ticks_per_beat: int = _DEFAULT_PPQ,
    tempo: int = _DEFAULT_TEMPO,
    note_duration: int = 240,
    gap: int = 48,
    channel: int = 0,
    velocity: int = 90,
) -> Path:
    """Write symbols as sequential MIDI notes in a Type 0 .mid file."""
    if not 1 <= ticks_per_beat <= 0x7FFF:
        raise ValueError("ticks_per_beat must be in the range 1..32767")
    if not 1 <= tempo <= 0xFFFFFF:
        raise ValueError("tempo must be in the range 1..16777215 microseconds")
    if note_duration < 1 or gap < 0:
        raise ValueError("note_duration must be positive and gap cannot be negative")
    if not 0 <= channel <= 15 or not 1 <= velocity <= 127:
        raise ValueError("channel must be 0..15 and velocity must be 1..127")

    # Events are scheduled sequentially. Each note-off precedes the next note-on.
    track = bytearray()
    track.extend(b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big"))
    elapsed_since_previous = 0
    for event in events:
        symbol = event.symbol if isinstance(event, SymbolEvent) else event
        note = midi_note_for_symbol(symbol)
        track.extend(_vlq(elapsed_since_previous))
        track.extend(bytes((0x90 | channel, note, velocity)))
        track.extend(_vlq(note_duration))
        track.extend(bytes((0x80 | channel, note, 0)))
        elapsed_since_previous = gap
    track.extend(_vlq(elapsed_since_previous))
    track.extend(b"\xff\x2f\x00")

    header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ticks_per_beat)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(header + b"MTrk" + struct.pack(">I", len(track)) + track)
    return destination


def read_midi(path: str | Path) -> list[SymbolEvent]:
    """Read the supported Type 0/one-track MIDI profile into ordered symbol events.

    Running status, tempo meta-events, and note-on with velocity zero as note-off
    are supported. Unsupported note pitches and overlapping notes are rejected
    rather than silently changing a program.
    """
    raw = Path(path).read_bytes()
    if len(raw) < 14 or raw[:4] != b"MThd":
        raise MidiError("not a valid Standard MIDI File: missing MThd header")
    header_length = struct.unpack_from(">I", raw, 4)[0]
    if header_length < 6 or len(raw) < 8 + header_length:
        raise MidiError("truncated or invalid MIDI header")
    file_format, track_count, division = struct.unpack_from(">HHH", raw, 8)
    if file_format != 0 or track_count != 1:
        raise MidiError("v0.1 supports Standard MIDI File Type 0 with one track")
    if division & 0x8000 or division == 0:
        raise MidiError("v0.1 requires a positive PPQ MIDI time division")

    track_offset = 8 + header_length
    if raw[track_offset:track_offset + 4] != b"MTrk":
        raise MidiError("missing MIDI track chunk")
    if track_offset + 8 > len(raw):
        raise MidiError("truncated MIDI track header")
    track_length = struct.unpack_from(">I", raw, track_offset + 4)[0]
    start = track_offset + 8
    end = start + track_length
    if end > len(raw):
        raise MidiError("truncated MIDI track data")
    data = raw[start:end]

    offset = 0
    tick = 0
    seconds = 0.0
    tempo = _DEFAULT_TEMPO
    running_status: int | None = None
    active: tuple[int, int, float, int] | None = None
    decoded: list[tuple[int, SymbolEvent]] = []
    ended = False

    while offset < len(data):
        delta, offset = _read_vlq(data, offset)
        tick += delta
        seconds += delta * tempo / 1_000_000 / division
        if offset >= len(data):
            raise MidiError("missing MIDI event after delta time")

        first = data[offset]
        if first & 0x80:
            status = first
            offset += 1
        else:
            if running_status is None:
                raise MidiError("running status encountered without prior channel status")
            status = running_status

        if status == 0xFF:
            running_status = None
            if offset >= len(data):
                raise MidiError("truncated MIDI meta-event")
            meta_type = data[offset]
            offset += 1
            length, offset = _read_vlq(data, offset)
            payload_end = offset + length
            if payload_end > len(data):
                raise MidiError("truncated MIDI meta-event payload")
            payload = data[offset:payload_end]
            offset = payload_end
            if meta_type == 0x51:
                if length != 3:
                    raise MidiError("tempo meta-event must contain three bytes")
                tempo = int.from_bytes(payload, "big")
                if tempo == 0:
                    raise MidiError("MIDI tempo cannot be zero")
            elif meta_type == 0x2F:
                if length != 0:
                    raise MidiError("end-of-track meta-event must be empty")
                ended = True
                break
            continue

        if status in (0xF0, 0xF7):
            running_status = None
            length, offset = _read_vlq(data, offset)
            offset += length
            if offset > len(data):
                raise MidiError("truncated MIDI system-exclusive event")
            continue
        if status >= 0xF0:
            raise MidiError("unsupported MIDI system event")

        running_status = status
        kind = status & 0xF0
        channel = status & 0x0F
        size = 1 if kind in (0xC0, 0xD0) else 2
        if offset + size > len(data):
            raise MidiError("truncated MIDI channel event")
        first_data = data[offset]
        second_data = data[offset + 1] if size == 2 else 0
        if first_data & 0x80 or second_data & 0x80:
            raise MidiError("invalid MIDI data byte")
        offset += size

        if kind == 0x90 and second_data > 0:
            if active is not None:
                raise MidiError("v0.1 does not support overlapping MIDI notes")
            # Reject non-88inary pitched notes instead of silently dropping them.
            try:
                symbol = symbol_for_midi_note(first_data)
            except ValueError as exc:
                raise MidiError(str(exc)) from exc
            active = (symbol, channel, seconds, tick)
        elif kind == 0x80 or (kind == 0x90 and second_data == 0):
            if active is None:
                continue
            symbol, active_channel, started, started_tick = active
            if channel == active_channel and first_data == midi_note_for_symbol(symbol):
                decoded.append((started_tick, SymbolEvent(
                    symbol=symbol,
                    timestamp=started,
                    duration=max(0.0, seconds - started),
                    source="midi",
                )))
                active = None
        # Other channel messages (controllers, pressure, pitch bend, etc.) are ignored.

    if active is not None:
        raise MidiError("MIDI file ended while a note was still active")
    if not ended:
        raise MidiError("MIDI track is missing its end-of-track event")
    decoded.sort(key=lambda item: item[0])
    return [event for _, event in decoded]
