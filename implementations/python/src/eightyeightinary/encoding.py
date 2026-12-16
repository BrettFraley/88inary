"""Serialization helpers for the initial 88inary operand and program format."""

import math
import struct

from .parser import (
    BASE,
    INSTRUCTION_BEGIN,
    INSTRUCTION_END,
    OPERAND_SEPARATOR,
    PROGRAM_BEGIN,
    PROGRAM_END,
    TAG_BOOLEAN,
    TAG_FLOAT64,
    TAG_NULL,
    TAG_REGISTER,
    TAG_SYMBOL,
    TAG_UINT64,
    TAG_UTF8_TEXT,
    UINT64_MAX,
    BooleanOperand,
    Float64Operand,
    Instruction,
    NullOperand,
    Program,
    RegisterOperand,
    SymbolOperand,
    TextOperand,
    UInt64Operand,
)


def _digits(value: int, width: int) -> list[int]:
    if value < 0 or value >= BASE ** width:
        raise ValueError(f"value does not fit in {width} base-88 digits")
    result = [0] * width
    for index in range(width - 1, -1, -1):
        result[index] = value % BASE
        value //= BASE
    return result


def encode_operand(operand) -> list[int]:
    """Encode one typed operand as canonical symbol IDs."""
    if isinstance(operand, UInt64Operand):
        if (
            isinstance(operand.value, bool)
            or not isinstance(operand.value, int)
            or not 0 <= operand.value <= UINT64_MAX
        ):
            raise ValueError("UINT64 operand must be an unsigned 64-bit integer")
        return [TAG_UINT64, *_digits(operand.value, 10)]

    if isinstance(operand, Float64Operand):
        if isinstance(operand.value, bool) or not isinstance(operand.value, (int, float)):
            raise TypeError("FLOAT64 operand must be numeric")
        if not math.isfinite(operand.value):
            raise ValueError("FLOAT64 operand must be finite")
        bits = int.from_bytes(struct.pack(">d", operand.value), "big")
        return [TAG_FLOAT64, *_digits(bits, 10)]

    if isinstance(operand, TextOperand):
        if not isinstance(operand.value, str):
            raise TypeError("UTF8_TEXT operand must contain a string")
        raw = operand.value.encode("utf-8")
        result = [TAG_UTF8_TEXT, *_digits(len(raw), 4)]
        for byte in raw:
            result.extend((byte // BASE, byte % BASE))
        return result

    if isinstance(operand, SymbolOperand):
        if (
            isinstance(operand.value, bool)
            or not isinstance(operand.value, int)
            or not 0 <= operand.value <= 87
        ):
            raise ValueError("SYMBOL operand must be in the range 0..87")
        return [TAG_SYMBOL, operand.value]

    if isinstance(operand, RegisterOperand):
        if (
            isinstance(operand.index, bool)
            or not isinstance(operand.index, int)
            or not 0 <= operand.index <= 7
        ):
            raise ValueError("REGISTER index must be in the range 0..7")
        return [TAG_REGISTER, operand.index]

    if isinstance(operand, BooleanOperand):
        if not isinstance(operand.value, bool):
            raise TypeError("BOOLEAN operand must contain a bool")
        return [TAG_BOOLEAN, 1 if operand.value else 0]

    if isinstance(operand, NullOperand):
        return [TAG_NULL]

    raise TypeError(f"unsupported operand type: {type(operand).__name__}")


def encode_program(program: Program) -> tuple[int, ...]:
    """Serialize a Program into one framed canonical symbol sequence."""
    if not isinstance(program, Program):
        raise TypeError("encode_program() requires a Program")

    symbols = [PROGRAM_BEGIN]
    for instruction in program.instructions:
        if not isinstance(instruction, Instruction):
            raise TypeError("program instructions must be Instruction instances")
        if (
            isinstance(instruction.opcode, bool)
            or not isinstance(instruction.opcode, int)
            or instruction.opcode not in range(12)
        ):
            raise ValueError(f"unassigned or invalid opcode: {instruction.opcode}")

        symbols.extend((INSTRUCTION_BEGIN, instruction.opcode))
        for index, operand in enumerate(instruction.operands):
            if index:
                symbols.append(OPERAND_SEPARATOR)
            symbols.extend(encode_operand(operand))
        symbols.append(INSTRUCTION_END)

    symbols.append(PROGRAM_END)
    return tuple(symbols)
