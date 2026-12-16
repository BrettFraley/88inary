# Python Reference Implementation

This directory contains the first experimental host implementation of 88inary. Python is the reference proof of concept; language rules belong in the shared specification, not in Python-specific behavior.

## Setup

Install the core package and test tools:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Optional audio-device support:

```bash
python -m pip install -e ".[audio]"
```

The audio extra uses NumPy and sounddevice. A working PortAudio system library and audio devices are also required for live playback and recording. Core parsing, program encoding, and WAV synthesis do not require these optional packages.

## Current modules

- `events.py`: canonical symbol events.
- `values.py`: bounded 88-symbol value helper.
- `parser.py`: whole-program structural parser and typed operand model.
- `encoding.py`: typed operand and program serialization.
- `audio.py`: 88-note frequency mapping, sine-wave synthesis, WAV writing, and optional device `play()` / `listen()`.
- `vm.py`: machine state and canonical event intake.
- `__main__.py`: VM smoke-test entry point.

The Python import package is named `eightyeightinary` because Python module names cannot begin with a digit. The language and repository remain named 88inary.

## First audio profile

Generate a tiny framed program as a WAV file:

```bash
python examples/first_program_audio.py
```

With the optional audio dependencies and working PortAudio device support, use `--play` to play it or `--listen 3` to record three seconds of raw microphone PCM:

```bash
python examples/first_program_audio.py --play
python examples/first_program_audio.py --listen 3
```


The initial WAV profile is mono 16-bit PCM at 48 kHz, with 0.25-second sine tones and 0.05-second gaps. The audio layer maps symbol IDs to the 88 equal-tempered piano frequencies. The gaps are transport conveniences only; the parser never treats silence or duration as grammar.

The first audio module can synthesize and play symbol sequences and record raw microphone PCM. It does not yet decode microphone recordings into symbols. Acoustic recognition is a separate step and must report uncertainty rather than guessing.

## Current parser scope

The parser accepts one complete `PROGRAM_BEGIN ... PROGRAM_END` frame, validates instruction framing, recognizes the currently assigned opcodes (0–11), and decodes typed operands. It returns a `Program` representation but does not execute it. Opcode-specific operand counts, block constructs, control-flow extensions, and runtime semantics remain deferred.

See the shared documents in `../../specification/`, especially `grammar.md`, `operand-encoding.md`, and `audio-transport.md`.
