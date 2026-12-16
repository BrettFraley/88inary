# 88inary Architecture

**Status:** proposed architecture — version 0.2

## Purpose

88inary is an audio-native symbolic language and virtual machine. Programs may arrive as live sound, an electrical audio signal, an audio file, or MIDI. All transports must resolve to the same canonical sequence of 88inary symbols.

The initial execution model is **whole-program validation followed by execution**. The runtime receives a complete framed program, parses and validates it, and only then allows the VM to execute it. Incremental transport reception is permitted; incremental execution is not part of the initial model.

## Architectural layers

```text
Physical / stored source
    |
    v
Transport adapter
    |
    v
Canonical 88inary symbol events
    |
    v
Program framing and parser
    |
    v
Whole-program validation
    |
    v
Validated program representation
    |
    v
88inary virtual machine
    |
    v
Observable effects / output transport
```

### Transport layer

Examples include acoustic microphone input, electrical line-in, stored waveforms such as WAV, and MIDI files or live MIDI streams. Each adapter handles source-specific format, buffering, timestamps, and optional metadata.

### Canonical event layer

Adapters emit a common ordered representation. The VM and parser should not need to know whether a symbol originated from a microphone, file, or MIDI device. An event may contain a symbol identifier (0–87), timestamp, duration, and optional confidence/source metadata.

The symbol ID is the language-level identity. Timing metadata may support transport processing, diagnostics, or future extensions, but timing, rests, and silence do not define syntax in the initial grammar.

### Program parser and validator

The parser identifies explicit program and instruction boundaries, decodes operands according to the language grammar, and checks structural consistency. It produces a validated program representation or a structured error.

No instruction is executed during reception, parsing, or validation.

### VM layer

The VM owns instruction semantics and execution state: registers, memory, instruction pointer, control flow, and runtime errors. It accepts only a validated program representation in the initial execution model.

## Whole-program execution model

1. A transport adapter receives input and recognizes canonical symbol events in order.
2. The event sequence is assembled into a candidate program using explicit program framing.
3. The parser decodes instruction records, operands, and supported structural constructs.
4. The validator checks the complete program for syntax and statically checkable structural errors.
5. If any validation error exists, the candidate program is rejected and none of its instructions execute.
6. If validation succeeds, the validated program is supplied to the VM.
7. The VM executes the program according to the defined instruction semantics.

A transport may process input incrementally and buffer it as it arrives. This does not mean the VM executes incrementally. The initial implementation must wait for PROGRAM_END and successful validation.

Whole-program validation prevents execution of syntactically malformed or structurally invalid programs. It does not imply transactional execution: a runtime fault after execution begins may occur after earlier instructions have already changed VM state. Rollback and atomic execution are separate, future design questions.

## Host implementations

Python is the initial reference implementation. Kotlin/Native is the intended primary implementation target. Kotlin/Native's LLVM-based backend compiles the VM implementation to a native binary; incoming 88inary programs remain interpreted by the VM.

The language specification must remain independent of either host language. Both implementations must follow the same symbol assignments, grammar, validation rules, and execution semantics.

## Initial design constraints

- All 88 symbols have stable note identities, numbered 0–87.
- IDs 0–23 form the proposed initial instruction-opcode bank.
- IDs 24–31 form the proposed structural grammar bank.
- IDs 32–47 are proposed control-flow extensions.
- IDs 48–87 remain unallocated.
- Program and instruction boundaries are explicit symbols, not inferred from silence.
- Timing and duration do not determine syntax.
- The entire program is validated before any instruction executes.
- Receiving a symbol event is not the same as decoding or executing an instruction.

## Open questions

- Final operand and value encoding.
- Exact grammar for nested blocks and control-flow constructs.
- Branch target representation and static validation.
- Runtime error behavior and state preservation.
- Program size limits and buffering policy.
- Output encoding and transport.
- Whether future versions should support incremental/streaming execution.
