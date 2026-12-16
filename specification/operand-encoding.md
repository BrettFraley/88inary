# Operand Encoding — Proposed v0.1

**Status:** proposed; initial Python reference format.

This document defines a self-delimiting representation for the first useful operand types. It does not finalize instruction arity or execution semantics.

## 1. Principle

An operand begins with a type-tag symbol. Its payload length is either fixed by that type or explicitly encoded. Payload symbols may have any ID from 0 through 87; while the parser is consuming a payload, those IDs are data, not opcodes or grammar markers.

Operands are separated by the existing OPERAND_SEPARATOR symbol (ID 28). The first operand follows the opcode directly; separators appear only between operands.

```text
INSTRUCTION_BEGIN OPCODE OPERAND OPERAND_SEPARATOR OPERAND INSTRUCTION_END
```

An instruction with no operands has no separator.

## 2. Initial type tags

The following IDs are provisionally allocated from the unassigned extension range:

| ID | Tag | Payload |
|---:|---|---|
| 48 | UINT64 | Exactly 10 base-88 digits |
| 49 | FLOAT64 | Exactly 10 base-88 digits containing an IEEE-754 binary64 bit pattern |
| 50 | UTF8_TEXT | 4 base-88 length digits, then 2 base-88 digits per UTF-8 byte |
| 51 | SYMBOL | Exactly 1 symbol ID |
| 52 | REGISTER | Exactly 1 digit, restricted to 0–7 |
| 53 | BOOLEAN | Exactly 1 digit: 0 or 1 |
| 54 | NULL | No payload |

These tags are data-type markers, not executable instructions.

## 3. Base-88 digits

Every symbol ID from 0 through 87 is a base-88 digit. Multi-digit quantities are encoded most-significant digit first.

For a nonnegative integer N, its fixed-width representation is the base-88 expansion padded on the left with zero digits. Decoders reject values that exceed the range of the associated type.

- UINT64 uses 10 digits. The decoded value must be at most 2^64 - 1.
- FLOAT64 uses 10 digits representing the 64-bit IEEE-754 bit pattern as an unsigned integer. Non-finite values (NaN and positive/negative infinity) are invalid in v0.1.
- UTF8_TEXT uses 4 digits for the UTF-8 byte length. This permits lengths from 0 through 88^4 - 1 bytes.

## 4. UTF-8 text payload

After the four-digit byte length, each UTF-8 byte is represented by two base-88 digits:

`high = byte // 88`
`low = byte % 88`

The decoder reconstructs `byte = high * 88 + low`. The high digit must be 0, 1, or 2, and the reconstructed value must be at most 255. The complete byte sequence must decode as valid UTF-8.

The length counts bytes, not Unicode characters. This preserves all valid Unicode text without assigning separate symbols to every character.

## 5. Initial operand model

The parser returns typed operands:

- unsigned 64-bit integer
- finite 64-bit floating-point number
- UTF-8 text
- one canonical symbol ID
- register reference (0–7)
- boolean
- null

There is no implicit conversion between types. A raw symbol value is distinct from a register reference and from an integer.

## 6. Validation

The parser rejects:

- unknown type tags;
- truncated fixed-width payloads;
- text lengths that exceed available input;
- invalid byte pairs or invalid UTF-8;
- register indices outside 0–7;
- boolean payloads other than 0 or 1;
- non-finite FLOAT64 values;
- missing operands after a separator;
- unexpected separators or structural markers.

Opcode-specific operand counts and type constraints remain a later validation stage. The first parser can preserve any well-formed typed operand list without claiming that a particular opcode can execute it.

## 7. Deferred

Signed integers, arbitrary precision integers, arrays, maps, nested compound values, byte strings, and literal escaping are not assigned in this proposal. The initial VM's unsigned 64-bit machine-word model aligns with UINT64. These definitions may be extended only through an explicit specification revision.
