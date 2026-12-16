# Structural Grammar and Program Validation

**Status:** proposed specification — version 0.2  
**Branch:** `structural-grammar-v0.2`

This document proposes the initial structural grammar for 88inary. It defines framing and validation principles while deliberately leaving detailed operand encoding and some control-flow semantics open.

## 1. Design goals

- Use the 88-note vocabulary for both instructions and grammar.
- Give programs and individual instructions explicit boundaries.
- Support future nested structures without relying on silence or timing.
- Keep parsing independent of audio, MIDI, Python, and Kotlin implementation details.
- Validate a complete program before allowing execution.
- Avoid assigning symbols to features before their grammar is understood.

## 2. Proposed symbol banks

| IDs | Role | Allocation |
|---|---|---|
| 0–23 | Instruction opcodes | Reserved instruction bank; 0–11 provisionally assigned |
| 24–31 | Structural grammar | Proposed markers below |
| 32–47 | Control-flow extensions | Candidate vocabulary; semantics not frozen |
| 48–87 | Future vocabulary | Unallocated |

### Structural markers

| ID | Name | Proposed function |
|---:|---|---|
| 24 | PROGRAM_BEGIN | Opens one complete program |
| 25 | PROGRAM_END | Closes one complete program |
| 26 | INSTRUCTION_BEGIN | Opens one instruction record |
| 27 | INSTRUCTION_END | Closes one instruction record |
| 28 | OPERAND_SEPARATOR | Separates adjacent operands |
| 29 | BLOCK_BEGIN | Opens a nested structural block |
| 30 | BLOCK_END | Closes a structural block |
| 31 | RESERVED | Unassigned |

These assignments are provisional until the grammar and examples are reviewed.

## 3. Core grammar shape

The initial conceptual grammar is:

```text
PROGRAM_BEGIN
    INSTRUCTION_BEGIN
        OPCODE
        OPERANDS...
    INSTRUCTION_END
    ...
PROGRAM_END
```

In abstract notation:

```text
program           := PROGRAM_BEGIN program_item* PROGRAM_END
instruction       := INSTRUCTION_BEGIN opcode operand_list? INSTRUCTION_END
operand_list      := operand (OPERAND_SEPARATOR operand)*
```

This is a structural outline, not a complete formal grammar. The definition of `operand`, legal nested constructs, and whether every opcode has fixed operand arity remain open.

An instruction's opcode is the first instruction-level symbol after INSTRUCTION_BEGIN. The opcode must belong to the instruction bank (IDs 0–23), subject to the final rule for any future extension banks.

## 4. Program and instruction boundaries

- A program begins with exactly one PROGRAM_BEGIN marker.
- A complete program ends with its matching PROGRAM_END marker.
- Programs are not nested in the initial grammar.
- Each ordinary instruction is enclosed by INSTRUCTION_BEGIN and INSTRUCTION_END.
- Instruction records cannot be nested inside other instruction records.
- A complete program may contain multiple instruction records.
- Structural markers are interpreted according to parser state; they are not ordinary operand values unless a future escaping or literal-symbol rule explicitly permits that use.

A decoder must reject unexpected, missing, or mismatched framing markers.

## 5. Blocks and nesting

BLOCK_BEGIN and BLOCK_END are reserved as the proposed paired delimiters for nested structures. The intended parser model uses a stack to match properly nested block boundaries.

Example shape:

```text
PROGRAM_BEGIN
    ...instruction records...
    BLOCK_BEGIN
        ...nested content...
    BLOCK_END
    ...instruction records...
PROGRAM_END
```

This example illustrates the intended nesting capability, not a final rule that blocks may contain arbitrary instruction records. The legal placement of blocks relative to instruction records, and how IF/ELSE/loop constructs use them, must be specified before those constructs are executable.

## 6. Control-flow extension candidates

IDs 32–47 are a proposed control-flow vocabulary, including conditional, loop, call/return, comparison, and multi-way selection concepts. Candidate names are listed in [instruction-set.md](instruction-set.md).

The parser and VM must not assume these names have finalized semantics. In particular, the design must decide whether IF/ELSE/END_IF and LOOP_BEGIN/LOOP_END are grammar-level constructs, instruction opcodes, or a combination of structural markers and ordinary instructions.

Existing provisional JUMP (10) and JZ (11) assignments remain unchanged.

## 7. Timing-independent parsing

The initial grammar is determined only by the ordered sequence of canonical symbol IDs.

- Silence is not a token.
- A rest is not a program or instruction delimiter.
- Event duration does not terminate a construct.
- Inter-event delay does not change parse state.
- Timing metadata may be retained but is ignored for syntactic decisions.

This rule avoids ambiguity caused by noisy audio, different playback systems, variable performance tempo, or slow transmission.

## 8. Whole-program validation

The initial execution model has two distinct phases.

### Phase A: receive, parse, and validate

1. Receive canonical symbol events in order.
2. Locate PROGRAM_BEGIN.
3. Accumulate symbols until PROGRAM_END.
4. Parse all instruction and structural boundaries.
5. Decode operands using the defined operand rules.
6. Check structural pairing, required operands, opcode validity, and all other statically checkable constraints.
7. Produce either a validated program representation or a structured validation error.

### Phase B: execute

Only a successfully validated program may be passed to the VM.

If the program is incomplete, malformed, or fails validation, none of its instructions execute. The VM must not execute an instruction as soon as its INSTRUCTION_END marker arrives.

Whole-program validation is not the same as transactional execution. Runtime errors can still occur after execution starts; whether runtime effects should be rolled back is a separate question.

## 9. Concatenation and incomplete input

The transport may carry multiple programs sequentially:

```text
PROGRAM_BEGIN ... PROGRAM_END
PROGRAM_BEGIN ... PROGRAM_END
```

Each program is parsed and validated independently. The initial model does not permit an unframed sequence to be treated as an executable program.

If input terminates before PROGRAM_END, the candidate program is incomplete and must not execute. If a new PROGRAM_BEGIN appears before the current program closes, the current program is malformed; the parser must report the error rather than guessing how to recover.

## 10. Error categories to support

The initial parser should distinguish at least:

- Missing PROGRAM_BEGIN.
- Missing PROGRAM_END / truncated program.
- Unexpected PROGRAM_BEGIN while a program is open.
- Instruction outside a program.
- Missing INSTRUCTION_BEGIN or INSTRUCTION_END.
- Invalid opcode position or unassigned opcode.
- Unexpected or mismatched structural marker.
- Invalid block nesting.
- Missing, excess, or malformed operands once operand rules are finalized.
- Unrecognized or lost symbol event reported by the transport/recognition layer.

Exact error codes and recovery behavior remain implementation details to standardize later.

## 11. Explicitly deferred

The following are not defined by this proposal:

- Numeric and operand encoding.
- Literal use of structural symbols as data, including escape rules.
- Exact operand counts and types for each opcode.
- Final semantics for IDs 32–47.
- Whether block constructs are syntactic sugar or directly executable structures.
- Branch target representation and static target validation.
- Maximum program size and buffering limits.
- Streaming execution. The initial VM always waits for a complete validated program.
- Timing-based language constructs. They are outside the initial grammar.
