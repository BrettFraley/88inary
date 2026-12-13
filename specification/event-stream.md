# Canonical Event Stream

**Status:** proposed conceptual model

## Purpose

Every input adapter should produce the same logical event type. This isolates the VM from microphone APIs, audio-file formats, and MIDI-specific structures.

## Conceptual event

| Field | Meaning |
|---|---|
| `symbol` | Canonical symbol identifier, tentatively 0–87 |
| `timestamp` | Start time in a defined monotonic time base |
| `duration` | Event duration in a defined unit |
| `confidence` | Optional recognition confidence for noisy transports |
| `source` | Optional diagnostic source label |

This is illustrative only. The serialized format and units are not finalized.

## Adapter responsibilities

### Microphone / line input

Convert sampled audio into recognized symbols and timing information. Keep capture callbacks small and move analysis to a worker or processing loop.

### Audio file

Read and analyze the waveform incrementally. Avoid requiring the entire file to be loaded into memory.

### MIDI

Convert note-on/note-off and timing information into the canonical event representation. Preserve useful velocity and channel metadata as optional source information.

## Ordering and backpressure

The stream needs a defined event ordering rule. Adapters should also have a bounded buffering policy so a slow VM cannot cause unlimited memory growth.

The event stream represents recognized symbolic events. It is not itself the instruction set, and it is not a copy of raw audio samples.
