# Instruction Set and Symbol Banks — Proposed Draft

**Status:** proposed specification — version 0.2  
**Branch:** `structural-grammar-v0.2`

## 1. Permanent symbol identity

The 88inary symbol identifiers are permanently tied to the 88 keys of a standard piano keyboard.

- Symbol IDs are zero-based, from `0` through `87`.
- Symbol `0` is A0: MIDI note `21`, nominal frequency `27.50 Hz`.
- Each next symbol advances by one semitone.
- Symbol `87` is C8: MIDI note `108`.

The mapping is independent of transport or recognition method. Acoustic audio, electrical audio, WAV data, and MIDI must resolve to the same canonical symbol ID.

Every instruction opcode is itself one of these note symbols. Structural markers and future grammar symbols also use this same vocabulary; they do not create a second symbol system.

## 2. Proposed vocabulary banks

The initial allocation divides the 88 symbols into functional ranges. These ranges organize the design; they do not imply that every symbol in a range is already assigned or that all future uses must fit the current proposal.

| Symbol IDs | Count | Proposed role | Status |
|---|---:|---|---|
| 0–23 | 24 | Core instruction opcode bank | Reserved for instructions; 0–11 provisionally assigned |
| 24–31 | 8 | Program, instruction, operand, and block grammar | Proposed structural assignments |
| 32–47 | 16 | Conditional logic and control-flow extensions | Proposed candidates; semantics open |
| 48–87 | 40 | Future vocabulary and extensions | Unallocated |

The first 24 symbols are reserved as the initial instruction-opcode bank. The first twelve assignments below are retained. IDs 12–23 are reserved for additional instructions but are not assigned yet.

IDs 24–31 are grammar symbols, not ordinary executable opcodes. IDs 32–47 are a proposed control-flow family; individual names and semantics remain subject to review. IDs 48–87 remain unallocated.

## 3. Initial twelve instruction assignments

The numeric IDs and corresponding notes define each operation's identity. Names describe the proposed initial meaning.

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

Frequencies are nominal equal-tempered note frequencies referenced to A4 = 440 Hz. The MIDI note number is the exact discrete identity; acoustic recognition must account for tuning tolerance and transport characteristics.

## 4. Structural grammar bank: proposed IDs 24–31

| Symbol ID | Proposed name | Proposed role |
|---:|---|---|
| 24 | PROGRAM_BEGIN | Marks the beginning of one complete program |
| 25 | PROGRAM_END | Marks the end of one complete program |
| 26 | INSTRUCTION_BEGIN | Marks the beginning of one instruction record |
| 27 | INSTRUCTION_END | Marks the end of one instruction record |
| 28 | OPERAND_SEPARATOR | Separates operands within an instruction |
| 29 | BLOCK_BEGIN | Opens a structured block |
| 30 | BLOCK_END | Closes a structured block |
| 31 | RESERVED | Held open for a future grammar need |

These are proposed assignments, not yet frozen. The parser must distinguish structural markers from opcode symbols by their grammar context.

An instruction record has the conceptual form:

`INSTRUCTION_BEGIN, OPCODE, [OPERANDS], INSTRUCTION_END`

A program has the conceptual form:

`PROGRAM_BEGIN, [PROGRAM CONTENT], PROGRAM_END`

The exact rules for operand values, separator use, and blocks are specified as open design work in [grammar.md](grammar.md).

## 5. Control-flow bank: proposed IDs 32–47

The following is a candidate vocabulary for conditional logic and control flow. It is intentionally a proposal rather than a finalized opcode table.

| Symbol ID | Candidate name | Candidate role |
|---:|---|---|
| 32 | IF | Conditional structure |
| 33 | ELSE | Alternative conditional path |
| 34 | END_IF | Closes a conditional structure |
| 35 | LOOP_BEGIN | Opens a loop structure |
| 36 | LOOP_END | Closes a loop structure |
| 37 | BREAK | Exits the current loop |
| 38 | CONTINUE | Continues at the next loop iteration |
| 39 | CALL | Calls a routine or instruction sequence |
| 40 | RETURN | Returns from a call |
| 41 | JUMP_IF_NONZERO | Conditional branch when a value is nonzero |
| 42 | JUMP_IF_EQUAL | Conditional branch on equality |
| 43 | JUMP_IF_GREATER | Conditional branch on greater-than |
| 44 | JUMP_IF_LESS | Conditional branch on less-than |
| 45 | COMPARE | Compares values and records a result |
| 46 | SWITCH | Begins multi-way selection |
| 47 | CASE | Identifies a selection case |

These candidates must be reconciled with the structural grammar before assignment is finalized. In particular, IF/ELSE/END_IF and loop markers may be represented as grammar constructs rather than executable opcodes. JUMP and JZ at IDs 10 and 11 remain unchanged; the proposed bank extends rather than silently replaces them.

## 6. Initial instruction intent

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

These descriptions establish intent only. Operand encoding, widths, signedness, arithmetic overflow, division-by-zero behavior, and exact instruction lengths remain open.

## 7. Timing-independent grammar

The initial grammar is based exclusively on the ordered sequence of canonical symbol events and explicit structural markers.

- Rests and silence do not begin or end programs or instructions.
- Event duration does not determine grammatical boundaries.
- Gaps between events do not change the syntactic meaning of a program.
- Timing metadata may be retained by the event layer for diagnostics or later language extensions, but the v0.2 parser must not use it to infer syntax.
- A missing or unrecognized symbol is handled as an input or decoding error; it is never silently replaced by a rest or delimiter.

## 8. Whole-program validation and execution

The initial VM uses whole-program mode only:

1. Receive a complete, explicitly framed program.
2. Parse its program, instruction, operand, and block structure.
3. Validate the complete program before execution.
4. If validation fails, reject the program and execute none of it.
5. If validation succeeds, pass the validated representation to the VM for execution.

The VM must not execute instructions while a program is still arriving or being parsed. Instruction-by-instruction streaming execution may be considered as a future execution mode, but it is outside this initial specification.

Whole-program validation guarantees that syntactic and statically checkable structural errors are found before execution. It does not, by itself, guarantee transactional rollback if a runtime error occurs after execution has begun.

## 9. Event stream versus decoded instructions

The canonical event stream is distinct from decoded instructions:

1. A transport adapter recognizes or reads note events.
2. Events are represented as canonical symbol IDs with timing and optional metadata.
3. The parser groups the ordered symbols into a complete program and validates its structure.
4. The VM executes only the validated program.

Receiving a symbol event does not itself execute an instruction or advance the instruction pointer.

## 10. Deliberately open decisions

1. Exact operand encoding: fixed-width, length-prefixed, tagged, or self-delimiting.
2. Whether OPERAND_SEPARATOR is mandatory or optional, and how nested/compound operands are represented.
3. How register IDs, memory addresses, and larger values are encoded.
4. Whether numeric values use ordinary binary host representation, radix-88, or another specified encoding.
5. Exact grammar and semantics for blocks, IF/ELSE, loops, calls, and returns.
6. How branch targets are represented and validated.
7. Arithmetic width, signedness, overflow, and division-by-zero rules.
8. Error reporting for truncated, malformed, or concatenated programs.
9. Whether a future streaming execution mode can reuse the same validated instruction format.

No Python or Kotlin opcode implementation should be treated as authoritative until the corresponding language-level rules are finalized here.
