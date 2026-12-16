import struct

import pytest

from eightyeightinary.events import SymbolEvent
from eightyeightinary.parser import (
    ProgramParseError,
    RegisterOperand,
    TextOperand,
    UInt64Operand,
    parse_program,
)


def events(*symbols):
    return [SymbolEvent(symbol) for symbol in symbols]


def digits(value, width):
    result = [0] * width
    for index in range(width - 1, -1, -1):
        result[index] = value % 88
        value //= 88
    assert value == 0
    return result


def text_payload(value):
    raw = value.encode("utf-8")
    symbols = digits(len(raw), 4)
    for byte in raw:
        symbols.extend((byte // 88, byte % 88))
    return symbols


def test_parse_empty_program():
    program = parse_program(events(24, 25))
    assert program.instructions == ()


def test_parse_instruction_without_operands():
    program = parse_program(events(24, 26, 0, 27, 25))
    assert len(program.instructions) == 1
    assert program.instructions[0].opcode == 0
    assert program.instructions[0].operands == ()


def test_parse_uint64_and_register_operands():
    symbols = [24, 26, 2, 52, 0, 28, 48]
    symbols.extend(digits(123456, 10))
    symbols.extend([27, 25])

    instruction = parse_program(events(*symbols)).instructions[0]
    assert instruction.operands == (RegisterOperand(0), UInt64Operand(123456))


def test_parse_utf8_text_operand():
    symbols = [24, 26, 0, 50]
    symbols.extend(text_payload("88inary 🎹"))
    symbols.extend([27, 25])

    instruction = parse_program(events(*symbols)).instructions[0]
    assert instruction.operands == (TextOperand("88inary 🎹"),)


def test_reject_missing_program_end():
    with pytest.raises(ProgramParseError, match="missing PROGRAM_END"):
        parse_program(events(24, 26, 0, 27))


def test_reject_unassigned_opcode():
    with pytest.raises(ProgramParseError, match="opcode"):
        parse_program(events(24, 26, 12, 27, 25))


def test_reject_missing_operand_after_separator():
    with pytest.raises(ProgramParseError, match="missing operand"):
        parse_program(events(24, 26, 2, 52, 0, 28, 27, 25))


def test_reject_missing_operand_separator():
    symbols = [24, 26, 2, 52, 0, 52, 1, 27, 25]
    with pytest.raises(ProgramParseError, match="must be separated"):
        parse_program(events(*symbols))


def test_reject_invalid_register_index():
    with pytest.raises(ProgramParseError, match="REGISTER index"):
        parse_program(events(24, 26, 2, 52, 8, 27, 25))


def test_reject_trailing_symbols_after_program():
    with pytest.raises(ProgramParseError, match="after PROGRAM_END"):
        parse_program(events(24, 25, 0))
