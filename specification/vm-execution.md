# Initial VM Execution Profile — Proposed Draft

**Status:** Python reference implementation profile  
**Version:** 0.1

This document defines the first executable subset. It is an initial implementation contract, not a claim that the entire language design is frozen.

## Machine model

- Eight unsigned 64-bit registers: R0–R7.
- 256 unsigned 64-bit memory cells: addresses 0–255.
- The instruction pointer addresses zero-based instructions in the parsed program.
- Programs are parsed before execution. Runtime errors stop execution; prior state changes are not rolled back.
- Arithmetic overflow and unsigned subtraction underflow are errors.
- Division is unsigned integer division.
- A configurable instruction-step limit prevents infinite loops.

## Opcode contracts

| ID | Instruction | Operands | Behavior |
|---:|---|---|---|
| 0 | NOP | none | No state change |
| 1 | HALT | none | Stop execution |
| 2 | LOAD | REGISTER destination, UINT64 immediate | Load an immediate into a register |
| 3 | MOVE | REGISTER destination, REGISTER source | Copy register |
| 4 | STORE | UINT64 address, REGISTER source | Store register in memory |
| 5 | READ | REGISTER destination, UINT64 address | Read memory into register |
| 6 | ADD | REGISTER destination, REGISTER left, REGISTER right | Unsigned addition |
| 7 | SUB | REGISTER destination, REGISTER left, REGISTER right | Unsigned subtraction; underflow errors |
| 8 | MUL | REGISTER destination, REGISTER left, REGISTER right | Unsigned multiplication |
| 9 | DIV | REGISTER destination, REGISTER numerator, REGISTER denominator | Unsigned integer division; zero errors |
| 10 | JUMP | UINT64 instruction index | Unconditional branch |
| 11 | JZ | REGISTER test, UINT64 instruction index | Branch if register is zero |

A branch target may be from zero through the instruction count inclusive. A target equal to the instruction count exits the program. HALT advances the instruction pointer to the following instruction and sets the halted flag.

The first execution profile accepts only operand types shown above. Other currently parsable types are reserved for later instruction semantics.

## Python API

`VirtualMachine.execute(program)` executes a parsed `Program` and returns its `MachineState`. The VM retains an instruction trace. `VMExecutionError` reports runtime failures.
