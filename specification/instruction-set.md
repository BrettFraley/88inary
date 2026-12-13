# Instruction Set — Design Notes

**Status:** not yet specified. No opcode assignments are final.

## Goals

The first instruction set should be small enough to implement and test, but expressive enough to demonstrate:
- loading and moving values,
- arithmetic and comparison,
- mode changes,
- conditional and unconditional control flow,
- reading input and producing output,
- halting or yielding execution.

## Questions to resolve

1. Does one symbol represent one opcode, or can an instruction be a sequence?
2. Are operands encoded as following symbols, in a separate mode, or in a structured event group?
3. How does an instruction indicate its length?
4. Are instructions fixed-width, variable-width, or self-delimiting?
5. What happens when a stream ends halfway through an instruction?

## Initial implementation guidance

Do not assign permanent numeric opcodes until symbol numbering and instruction framing have been explored. Use named constants in implementations so experimental assignments can change without scattering magic numbers.

A future first milestone could define a tiny subset such as `NOOP`, `LOAD`, `ADD`, `JUMP`, `OUTPUT`, and `HALT`, with explicit operand rules and tests.
