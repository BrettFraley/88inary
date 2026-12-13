# Input Transports

Transport adapters turn source-specific input into canonical 88inary events.

Planned adapters:
- `microphone/`: acoustic microphone and direct electrical/line input.
- `audio-file/`: incremental decoding of stored waveforms such as WAV.
- `midi/`: conversion of MIDI note and timing events.

Adapters should not implement VM instruction semantics. See `specification/event-stream.md`.
