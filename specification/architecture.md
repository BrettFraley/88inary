# 88inary Architecture

**Status:** exploratory draft — version 0.1

## Purpose

88inary explores an audio-native symbolic language and virtual machine. Programs may arrive as live sound, an electrical audio signal, an audio file, or MIDI. The runtime should consume events incrementally and execute them as they become available.

## Architectural layers

```text
Physical / stored source
    |
    v
Transport adapter
    |
    v
Canonical 88inary event stream
    |
    v
Decoder and execution context
    |
    v
88inary virtual machine
    |
    v
Observable effects / output transport
```

### Transport layer

Examples include acoustic microphone input, electrical line-in, stored waveforms such as WAV, and MIDI files or live MIDI streams. Each adapter handles source-specific format, buffering, timestamps, and metadata.

### Event layer

Adapters emit a common representation. The VM should not need to know whether an event originated from a microphone, file, or MIDI device. An early event may contain a symbol identifier (proposed range 0–87), timestamp, duration, and optional confidence/source metadata.

### VM layer

The VM owns instruction semantics: decoding, modes, registers, memory, control flow, and program state. It consumes canonical events rather than raw audio samples.

## Streaming execution

1. A transport adapter receives input.
2. It recognizes or reads the next event.
3. It places the event into a bounded queue.
4. The VM consumes events in order.
5. The VM updates machine state and performs the defined behavior.

The design must define behavior for incomplete, delayed, corrupted, or interrupted input. Real-time audio callbacks should remain lightweight; expensive decoding and VM work should happen outside a time-critical callback.

## Host implementations

Python is the initial reference implementation. Kotlin/Native is a second implementation target. Kotlin/Native's LLVM-based backend compiles the VM implementation to a native binary; incoming 88inary programs remain interpreted by the VM.

The specification must remain independent of either host language.

## Open questions

- Is the canonical symbol set exactly 88 values numbered 0–87?
- Which pitches, frequencies, or signal features represent those symbols?
- Are octave and enharmonic distinctions meaningful?
- How are event boundaries and silence represented?
- Can modes be nested or stacked?
- What is the minimum useful register and memory model?
- How are errors, resets, and stream termination represented?
- How will output events be encoded and transmitted?
