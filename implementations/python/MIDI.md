# MIDI interchange (Python v0.1)

88inary can represent its 88 symbols as MIDI pitches **21 through 108**:

- Symbol 0 = MIDI note 21 (A0)
- Symbol 87 = MIDI note 108 (C8)

The Python reference implementation writes and reads Standard MIDI Files (SMF)
without third-party packages. The initial interchange profile is intentionally
small and deterministic:

- SMF Type 0, one track, positive PPQ time division.
- Sequential note events on one channel when exporting.
- Default tempo: 120 BPM (500,000 microseconds per quarter note).
- Default note length: 240 ticks; default inter-note gap: 48 ticks at 480 PPQ.
- Import supports running status, tempo changes, and note-on velocity zero as
  note-off. It rejects overlapping notes and pitched notes outside MIDI 21..108.
- MIDI timestamps and durations are returned as seconds in `SymbolEvent`.
  The current 88inary parser consumes symbol order; it does not yet assign
  semantics to event timing.

MIDI stores note events, not recorded sound. A MIDI file needs a synthesizer or
instrument to be heard as audio. WAV remains the current audible sine-wave format.

## Run the MIDI program examples

From `implementations/python`:

```bash
python examples/run_midi_programs.py
```

The script writes `generated_programs/*.mid`, reads each file back, parses the
recovered symbols, and executes the resulting program in the VM.

## API

```python
from eightyeightinary import read_midi, write_midi

write_midi(symbol_events, "program.mid")
events = read_midi("program.mid")
```

No MIDI package, NumPy, sound device, or microphone is required.
