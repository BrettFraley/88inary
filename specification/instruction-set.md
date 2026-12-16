# Instruction Set — Initial Draft

**Status:** draft — version 0.1  
**Branch:** `instruction-set-v0.1`

## 1. Symbol identity

The 88inary symbol identifiers are permanently tied to the 88 keys of a standard piano keyboard.

- Symbol IDs are zero-based, from `0` through `87`.
- Symbol `0` is A0: MIDI note `21`, nominal frequency `27.50 Hz`.
- Each next symbol advances by one semitone.
- Symbol `87` is C8: MIDI note `108`.

The mapping is independent of how a symbol is transported or recognized. Acoustic audio, electrical audio, WAV data, and MIDI must resolve to the same canonical symbol ID.

The instruction set assigns the first twelve symbol IDs as operation identifiers. The other symbols remain available for operands, values, sequences, timing, patterns, modes, framing, and future extensions. Their uses are not defined by this document.

## 2. Initial twelve instructions

These are the first proposed operation assignments. The numeric IDs and their corresponding notes are the defining identity; the names describe their initial meanings.

| Symbol ID | Piano key | MIDI note | Frequency (nominal) | Instruction | Initial purpose |
|---:|---|---:|---:|---|---|
| 0 | A0 | 21 | 27.50 Hz | NOP | Perform no operation |
| 1 | A♯0 / B♭0 | 22 | 29.14 Hz | HALT | Stop VM execution |
| 2 | B0 | 23 | 30.87 Hz | LOAD | Load an immediate value into a register |
| 3 | C1 | 24 | 32.70 Hz | MOVE | Copy a value between registers |
| 4 | C♯1 / D♭1 | 25 | 34.65 Hz | STORE | Write a register value to memory |
| 5 | D1 | 26 | 36.71 Hz | READ | Read a memory value into a register |
| 6 | D♯1 / E♭1 | 27 | 38.89 Hz | ADD | Add values |
| 7 | E1 | 28 | 41.20 Hz | SUB | Subtract values |
| 8 | F1 | 29 | 43.65 Hz | MUL | Multiply values |
| 9 | F♯1 / G♭1 | 30 | 46.25 Hz | DIV | Divide values |
| 10 | G1 | 31 | 49.00 Hz | JUMP | Set the instruction pointer to a target |
| 11 | G♯1 / A♭1 | 32 | 51.91 Hz | JZ | Jump to a target when a tested value is zero |

Frequencies are nominal equal-tempered note frequencies referenced to A4 = 440 Hz. Actual acoustic recognition must account for tuning tolerance and transport characteristics; the MIDI note number is an exact discrete identity.

## 3. Instruction intent

The initial operation vocabulary covers a minimal computational core:

- **Control:** NOP, HALT, JUMP, JZ
- **Data movement:** LOAD, MOVE, STORE, READ
- **Arithmetic:** ADD, SUB, MUL, DIV

Initial operand intent:

- LOAD takes a destination register and an immediate value.
- MOVE takes a destination register and a source register.
- STORE takes a memory destination and a source register.
- READ takes a destination register and a memory address.
- ADD, SUB, MUL, and DIV take a destination register and two input values or register references.
- JUMP takes a target instruction position.
- JZ takes a value to test and a target instruction position.

These operand descriptions establish intent only. Operand encoding, widths, signedness, arithmetic overflow, division-by-zero behavior, and exact instruction lengths remain open until the stream/framing design is agreed.

## 4. Instruction symbols versus event sequences

An instruction's opcode is always its assigned piano-note symbol. An instruction may be followed by additional symbols or event patterns that encode operands or modify interpretation, but those following symbols do not change the opcode-to-note mapping.

The canonical event stream remains distinct from decoded instructions:

1. A transport adapter recognizes or reads note events.
2. Events are represented as canonical symbol IDs with timing and optional metadata.
3. A decoder groups the event sequence into an instruction and its operands.
4. The VM executes the decoded instruction.

Timing, duration, repetition, silence, and patterns may carry meaning in the language. Their grammar is not specified here, and they must not be conflated with the identity of the opcode symbol.

## 5. Deliberately not included yet

This first set does not yet define dedicated input/output, comparison, stack, call/return, bitwise, or mode-switch instructions. Input and output can be designed as a later extension once the execution and transport boundaries are clearer.

Twelve operations are a starting core, not a limit on the language's eventual capabilities. The remaining 76 symbols are not reserved as future opcodes; they remain part of the shared symbol vocabulary and can have contextual roles.

## 6. Open decisions for the next design pass

1. Exact operand encoding and instruction framing: fixed-length, variable-length, or self-delimiting.
2. How register IDs, memory addresses, and larger values are represented using the symbol vocabulary.
3. Whether arithmetic operands are register-only or may include immediate values.
4. Whether JZ tests a register, a result/condition state, or another explicit value.
5. Arithmetic width, signedness, overflow, and division-by-zero rules.
6. How incomplete, malformed, or interrupted instruction sequences are handled.
7. How timing and pattern constructs interact with instruction boundaries.

No Python or Kotlin opcode implementation should be treated as authoritative until these language-level rules are settled here.
