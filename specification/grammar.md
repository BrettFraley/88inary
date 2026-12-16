# Structural Grammar and Program Validation

**Status:** proposed specification — parser proof of concept v0.3

This document defines the initial whole-program framing grammar. Typed operand payloads are defined in [operand-encoding.md](operand-encoding.md). The grammar is independent of audio, MIDI, Python, and Kotlin.

## 1. Symbol banks

| IDs | Role | Current status |
|---|---|---|
| 0–23 | Instruction opcodes | 0–11 assigned; 12–23 reserved |
| 24–31 | Structural grammar | 24–30 proposed; 31 reserved |
| 32–47 | Control-flow extensions | Candidates only; not accepted by v0.1 parser |
| 48–54 | Typed operand tags | Proposed in operand-encoding.md |
| 55–87 | Future vocabulary | Unallocated |

Structural markers:

| ID | Name | Function |
|---:|---|---|
| 24 | PROGRAM_BEGIN | Opens one complete program |
| 25 | PROGRAM_END | Closes one complete program |
| 26 | INSTRUCTION_BEGIN | Opens one instruction record |
| 27 | INSTRUCTION_END | Closes one instruction record |
| 28 | OPERAND_SEPARATOR | Separates adjacent operands |
| 29 | BLOCK_BEGIN | Reserved for future structured blocks |
| 30 | BLOCK_END | Reserved for future structured blocks |
| 31 | RESERVED | Unassigned |

## 2. Initial grammar

```text
program           := PROGRAM_BEGIN instruction* PROGRAM_END
instruction       := INSTRUCTION_BEGIN opcode operand_list? INSTRUCTION_END
operand_list      := operand (OPERAND_SEPARATOR operand)*
```

The opcode is the first symbol after INSTRUCTION_BEGIN. In parser v0.1, only assigned opcode IDs 0–11 are accepted. IDs 12–23 are reserved but are not valid opcodes until assigned.

The first operand follows the opcode directly. OPERAND_SEPARATOR is required between subsequent operands and is not placed before the first operand.

Each operand begins with one of the type tags 48–54. Its payload is decoded according to [operand-encoding.md](operand-encoding.md). Payload symbols are consumed by the operand decoder according to the tag's fixed or length-prefixed size; they are not reinterpreted as opcodes or structural markers while inside that payload.

## 3. Program and instruction boundaries

- A program begins with exactly one PROGRAM_BEGIN marker.
- A complete program ends with PROGRAM_END.
- Programs are not nested.
- Every instruction is enclosed by INSTRUCTION_BEGIN and INSTRUCTION_END.
- Instruction records cannot be nested.
- A program may contain zero or more instructions.
- Exactly one complete program is accepted by the initial `parse_program` API; trailing symbols are an error.
- Concatenated programs may be handled by a future stream-level API.

BLOCK_BEGIN and BLOCK_END are not accepted in parser v0.1. Their legal placement and semantics must be specified before support is added.

## 4. Timing-independent syntax

The parser uses only the ordered sequence of canonical symbol IDs.

- Silence is not a token.
- Rests do not begin or end programs or instructions.
- Event duration does not terminate a construct.
- Inter-event delay does not change parse state.
- Timing metadata may be retained by the transport but is ignored by the parser.

An audio transport may use a known tone-and-gap profile to locate acoustic symbol events. That transport timing does not become language grammar.

## 5. Whole-program validation

The initial execution model has two phases.

### Phase A: receive, parse, and validate

1. Receive canonical SymbolEvent objects in order.
2. Require PROGRAM_BEGIN at the start.
3. Parse every instruction and typed operand.
4. Validate framing, opcode assignment, operand tags, payload lengths, and type-specific constraints.
5. Produce a Program containing immutable Instruction and typed Operand records, or raise a ProgramParseError.

### Phase B: execute

Only a successfully parsed and validated Program may be passed to the VM. No instruction executes while a program is arriving or being parsed. The current parser does not execute instructions.

This structural validation does not yet check opcode-specific operand arity/types, branch targets, or runtime conditions. Those checks must be added before the VM begins executing programs.

Whole-program validation is not transactional execution: runtime errors after execution starts may still leave earlier state changes in place unless rollback is separately implemented.

## 6. Initial parser errors

The Python proof of concept rejects:

- missing or incorrect PROGRAM_BEGIN;
- missing PROGRAM_END or truncated instruction;
- nested PROGRAM_BEGIN;
- instruction content outside an instruction record;
- unassigned or invalid opcode;
- missing INSTRUCTION_END;
- missing, repeated, or misplaced OPERAND_SEPARATOR;
- unknown operand tag;
- truncated or malformed typed payload;
- invalid UTF-8, register index, boolean, or non-finite FLOAT64;
- symbols after PROGRAM_END.

The transport/recognition layer is responsible for reporting lost or uncertain acoustic symbols. The parser does not silently repair them.

## 7. Deferred

- Opcode-specific operand arity and type rules.
- Execution semantics for the assigned opcodes.
- Signed integers, arbitrary precision integers, arrays, maps, and compound values.
- Literal escaping and use of structural markers as untagged data.
- BLOCK_BEGIN/BLOCK_END and IDs 32–47 control-flow semantics.
- Branch target representation and static target validation.
- Maximum program size and buffering limits.
- Multiple concatenated programs in one parser call.
- Streaming execution.
- Acoustic symbol recognition and confidence thresholds.
