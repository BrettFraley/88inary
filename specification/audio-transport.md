# Audio Transport — Proposed v0.1

**Status:** proposed transport profile for the Python proof of concept.

## 1. Purpose

The audio layer converts canonical 88inary symbol events to and from acoustic signals. It is a transport adapter; it does not define program syntax or execute instructions.

The parser consumes ordered symbol IDs. It ignores event duration, silence, and timing metadata when deciding grammar.

## 2. Symbol frequencies

Symbol ID 0 is MIDI note 21 (A0, nominally 27.50 Hz). Each successive ID advances by one equal-tempered semitone. Symbol ID 87 is MIDI note 108 (C8).

For MIDI note n:

`frequency = 440 * 2 ** ((n - 69) / 12)`

The canonical symbol ID remains authoritative. Frequency is a physical representation and recognition may use a configurable tolerance.

## 3. Initial tone profile

The first synthetic test profile uses:

- sine wave;
- 48,000 samples per second;
- 16-bit mono PCM WAV output;
- 0.25 seconds per symbol tone;
- 0.05 seconds of silence between symbols;
- moderate amplitude with short attack/release ramps to reduce clicks.

These values are transport defaults, not language syntax. A receiver must not treat a gap as PROGRAM_END or INSTRUCTION_END.

The first audible demo should use midrange symbols because ordinary laptop speakers may not reproduce the lowest notes accurately. The full 88-note frequency mapping remains unchanged.

## 4. Python API boundary

The Python audio module should provide:

- symbol-to-frequency conversion;
- synthesis of a sequence of canonical events;
- WAV file writing using the Python standard library;
- optional playback and microphone recording through an installed audio backend.

Audio device support is optional. Core parsing, operand encoding, and WAV generation must remain usable without an audio device or third-party runtime dependency.

The first recording API may return captured PCM data. Reliable acoustic symbol recognition is a separate capability and must report uncertainty rather than silently inventing symbols.

## 5. Recognition limitations

A0 and A-sharp0 differ by approximately 1.64 Hz. A 0.25-second observation is not enough for a simple frequency-bin detector to distinguish every adjacent low note robustly. Real speakers, microphones, room acoustics, noise, and tuning error make this harder.

Therefore:

- 0.25-second tones are the initial playback/test format;
- initial recognition tests should use a suitable midrange subset;
- full-range recognition requires longer observations, improved estimators, calibration, or another explicitly specified transport profile;
- uncertain recognition must produce an error or low-confidence event, not a guessed symbol.

## 6. Separation of responsibilities

`audio source -> audio transport -> SymbolEvent sequence -> parser -> validated Program -> VM`

The audio transport may use timing to locate tone slots in its own recording format. The language parser must not use timing or silence to infer program structure.
