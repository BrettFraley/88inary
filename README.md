# 88inary

**An exploratory audio-native programming language and virtual machine.**

88inary investigates an 88-symbol vocabulary carried through musical notes, frequencies, audio files, and MIDI events. The long-term goal is a VM that interprets a live stream of symbols as it arrives, while also accepting stored programs and structured event sources.

This repository is an early design and prototyping workspace. The architecture and language are intentionally **not frozen**.

## Core idea

```text
Microphone / line-in ─┐
Audio file (e.g. WAV) ├─> transport adapters ─> 88inary event stream ─> VM
MIDI                 ─┘
```

Different transports feed one shared event model. The VM should not care whether events came from a microphone, a file, MIDI, or another future source.

## Design principles

1. Separate transport from meaning.
2. Support incremental, streaming execution.
3. Keep the specification independent of Python and Kotlin.
4. Explore before standardizing: 88 symbols, radix-88 numbers, 88-valued states, and binary implementation are distinct questions.
5. Use Python as the first reference implementation and Kotlin/Native as a native implementation target.
6. Eventually run shared conformance tests against both implementations.

## Repository map

```text
88inary/
├── README.md
├── LICENSE
├── .gitignore
├── specification/
├── implementations/
│   ├── python/
│   └── kotlin-native/
├── transports/
│   ├── microphone/
│   ├── audio-file/
│   └── midi/
├── examples/
└── tests/test-vectors/
```

See the individual directories for their README files and design notes.

## Current status

- [x] Initial repository structure and design notes
- [x] Initial Python reference-VM scaffold
- [x] Kotlin/Native project scaffold
- [ ] Define canonical symbol numbering and pitch mapping
- [ ] Define event framing, synchronization, and error handling
- [ ] Specify the first executable instruction set
- [ ] Implement a minimal end-to-end event-to-VM path
- [ ] Add shared conformance test vectors

## Python reference implementation

Requires Python 3.10 or newer.

```bash
cd implementations/python
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
python -m 88inary
```

## Kotlin/Native implementation

Requires a compatible JDK and Gradle. The Gradle wrapper is not included in this initial scaffold.

```bash
cd implementations/kotlin-native
gradle tasks
```

Inspect the available Gradle tasks for the native Linux target. Kotlin/Native compiles the VM implementation; incoming 88inary programs remain dynamic input interpreted by that VM.

## Important terminology

- **Symbol:** one member of the proposed 88-symbol vocabulary.
- **Transport:** the physical or file-based way symbols arrive.
- **Event:** a normalized occurrence in the logical stream, including symbol identity and timing metadata.
- **Adapter:** converts transport-specific input into canonical events.
- **VM:** interprets events according to 88inary execution semantics.
- **Mode:** contextual state that determines how a symbol or sequence is interpreted.

## Open design questions

No final decision has been made about whether the 88 symbols map one-to-one to piano pitches, whether the numeric system is radix 88, or whether the VM will expose native 88-valued logic. These questions should be explored independently.

The initial VM may use ordinary 64-bit host values and registers while representing 88inary symbols and values explicitly. That is an implementation strategy, not a commitment that the language is fundamentally binary.

## Develoment Tooling
Python, GCC, LLCM/Clang, CMake, Ninja, GDB, Java17, Kotlin 2.5.0, llama.cpp

## License

88inary is made available under the PolyForm Noncommercial License 1.0.0. Commercial use requires separate written permission from the copyright holder.
