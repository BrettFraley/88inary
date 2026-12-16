# Canonical Event Stream

**Status:** proposed conceptual model — updated for grammar v0.2

## Purpose

Every input adapter produces the same logical event type. This isolates the parser and VM from microphone APIs, audio-file formats, and MIDI-specific structures.

## Conceptual event

| Field | Meaning |
|---|---|
| `symbol` | Canonical symbol identifier, 0–87 |
| `timestamp` | Optional event time in a defined monotonic time base |
| `duration` | Optional event duration in a defined unit |
| `confidence` | Optional recognition confidence for noisy transports |
| `source` | Optional diagnostic source label |

The serialized event format and time units are not finalized. The event order is significant and must be preserved.

## Language-level meaning

The event stream is an ordered sequence of canonical 88inary symbols. The symbol ID carries language identity. The initial grammar uses explicit symbol markers for program, instruction, operand, and block structure.

**Timing is not syntax in the initial grammar.**

- Rests and silence do not delimit programs or instructions.
- Gaps between events do not alter grammatical meaning.
- Duration does not determine whether an instruction or program has ended.
- Timestamp and duration metadata may be retained for diagnostics, transport synchronization, or future extensions, but the v0.2 parser must ignore them when deciding grammatical boundaries.

A missing symbol is not equivalent to a rest or a structural marker. Input loss, unrecognized notes, and truncated programs must be reported through the transport/parser error path.

## Adapter responsibilities

### Microphone / line input

Convert sampled audio into recognized symbols. Capture callbacks should remain lightweight; analysis and buffering should happen outside a time-critical callback. Recognition confidence may be retained as metadata.

### Audio file

Read and analyze the waveform incrementally if useful for memory management. Incremental file reading does not imply incremental program execution: the complete framed program must be received and validated before execution.

### MIDI

Convert note events into canonical symbol events. Preserve useful velocity, channel, and timing data as optional metadata. MIDI note-off events and rests are transport/event details, not implicit 88inary grammar delimiters.

## Ordering, buffering, and program completion

Adapters must preserve event order and provide a bounded buffering policy. The parser accumulates a candidate program between explicit PROGRAM_BEGIN and PROGRAM_END markers.

The initial VM waits for a complete program and successful validation before execution. If the input ends before PROGRAM_END, the candidate is incomplete and must not execute.

The event stream represents recognized symbolic events. It is not itself the instruction set, decoded program, or raw audio samples.
