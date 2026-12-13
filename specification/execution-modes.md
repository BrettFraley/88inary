# Execution Modes

**Status:** exploratory draft

## Motivation

A symbol may need different interpretations depending on the current context. For example, a sequence could be interpreted as an instruction, numeric value, string, identifier, or control information.

Modes are a possible way to make this context explicit.

## Candidate modes

These are conceptual categories, not assigned mode codes:

- **Instruction:** interpret symbols as operations.
- **Numeric:** interpret symbols as digits or numeric values.
- **String:** interpret symbols as text data.
- **Identifier:** interpret a sequence as a name or reference.
- **Control:** interpret symbols as flow or runtime control markers.

## State model questions

Possible approaches include one active mode at a time, nested modes with explicit enter/exit operations, a mode stack, or instruction-specific interpretation without a persistent mode. Compare these approaches with small examples before selecting one.

## Required semantics

A specification will eventually need to define the initial mode after reset, how a mode is entered and exited, whether modes can nest, invalid-symbol behavior, and how mode state is saved across pauses or stream interruptions.
