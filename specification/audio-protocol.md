# Audio and Physical Transport Protocol

**Status:** exploratory draft

## Scope

This document concerns how symbols are physically transmitted and recognized. It does not define what those symbols mean to the VM.

## Candidate transports

- Acoustic sound captured by a microphone.
- Electrical audio signal received through line-in or another direct connection.
- Stored audio waveform, such as WAV.
- MIDI note and timing events.

A microphone is one possible input device, not a mandatory part of the architecture.

## Possible signal encodings

Ideas worth testing include distinct pitches, pure sine-wave frequencies, musical notes with defined pitch and octave, duration or silence encoding, and combinations or sequences of tones. No encoding is selected yet.

## Protocol problems to solve

A reliable stream protocol will need framing and synchronization, start/end markers or an equivalent mechanism, timing and clock tolerance, noise detection and recovery, error detection and possibly correction, handling of missing/duplicated/ambiguous events, and a reset/resynchronization strategy.

## Two-computer communication

For two-way communication, each computer needs an output path as well as an input path. The path could be acoustic (speaker to microphone) or electrical (audio output to line input). Directionality, feedback, echo, and half-duplex versus full-duplex operation will need explicit treatment.

## Early experiments

Start with generated test tones and a decoder that reports recognized events without executing them. Once recognition is measurable and repeatable, connect the event stream to the VM.
