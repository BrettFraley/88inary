"""Whole-program parser for the initial 88inary grammar."""

from dataclasses import dataclass
import math
import struct
from typing import TypeAlias

from .events import SymbolEvent


PROGRAM_BEGIN = 24
PROGRAM_END = 25
INSTRUCTION_BEGIN = 26
INSTRUCTION_END = 27
OPERAND_SEPARATOR = 28

ASSIGNED_OPCODES = frozenset(range(12))

TAG_UINT64 = 48
TAG_FLOAT64 = 49
TAG_UTF8_TEXT = 50
TAG_SYMBOL = 51
TAG_REGISTER = 52
TAG_BOOLEAN = 53
TAG_NULL = 54

BASE = 88
UINT64_MAX = (1 << 64) - 1


class ProgramParseError(ValueError):
    """Raised when a complete 88inary program is malformed."""


@dataclass(frozen=True, slots=True)
class UInt64Operand:
    value: int


@dataclass(frozen=True, slots=True)
class Float64Operand:
    value: float


@dataclass(frozen=True, slots=True)
class TextOperand:
    value: str


@dataclass(frozen=True, slots=True)
class SymbolOperand:
    value: int


@dataclass(frozen=True, slots=True)
class RegisterOperand:
    index: int


@dataclass(frozen=True, slots=True)
class BooleanOperand:
    value: bool


@dataclass(frozen=True, slots=True)
class NullOperand:
    pass


Operand: TypeAlias = (
    UInt64Operand
    | Float64Operand
    | TextOperand
    | SymbolOperand
    | RegisterOperand
    | BooleanOperand
    | NullOperand
)


@dataclass(frozen=True, slots=True)
class Instruction:
    opcode: int
    operands: tuple[Operand, ...]


@dataclass(frozen=True, slots=True)
class Program:
    instructions: tuple[Instruction, ...]


class _Reader:
    def __init__(self, symbols: list[int]) -> None:
        self.symbols = symbols
        self.position = 0

    def peek(self) -> int | None:
        if self.position >= len(self.symbols):
            return None
        return self.symbols[self.position]

    def take(self, label: str) -> int:
        value = self.peek()
        if value is None:
            raise ProgramParseError(f"unexpected end of input while reading {label}")
        self.position += 1
        return value

    def take_digits(self, count: int, label: str) -> list[int]:
        if len(self.symbols) - self.position < count:
            raise ProgramParseError(f"truncated {label}: expected {count} digits")
        digits = self.symbols[self.position:self.position + count]
        self.position += count
        return digits

    @staticmethod
    def base88_value(digits: list[int]) -> int:
        value = 0
        for digit in digits:
            value = value * BASE + digit
        return value

    def operand(self) -> Operand:
        tag = self.take("operand type tag")

        if tag == TAG_UINT64:
            value = self.base88_value(self.take_digits(10, "UINT64"))
            if value > UINT64_MAX:
                raise ProgramParseError("UINT64 operand exceeds 64-bit range")
            return UInt64Operand(value)

        if tag == TAG_FLOAT64:
            bits = self.base88_value(self.take_digits(10, "FLOAT64"))
            if bits > UINT64_MAX:
                raise ProgramParseError("FLOAT64 bit pattern exceeds 64-bit range")
            value = struct.unpack(">d", bits.to_bytes(8, "big"))[0]
            if not math.isfinite(value):
                raise ProgramParseError("FLOAT64 operand must be finite")
            return Float64Operand(value)

        if tag == TAG_UTF8_TEXT:
            length = self.base88_value(self.take_digits(4, "UTF8_TEXT length"))
            encoded = self.take_digits(length * 2, "UTF8_TEXT payload")
            raw = bytearray()
            for offset in range(0, len(encoded), 2):
                high, low = encoded[offset], encoded[offset + 1]
                if high > 2:
                    raise ProgramParseError("invalid UTF8_TEXT byte pair")
                byte = high * BASE + low
                if byte > 255:
                    raise ProgramParseError("UTF8_TEXT byte exceeds 255")
                raw.append(byte)
            try:
                return TextOperand(raw.decode("utf-8"))
            except UnicodeDecodeError as exc:
                raise ProgramParseError("UTF8_TEXT payload is not valid UTF-8") from exc

        if tag == TAG_SYMBOL:
            return SymbolOperand(self.take("SYMBOL payload"))

        if tag == TAG_REGISTER:
            index = self.take("REGISTER payload")
            if index > 7:
                raise ProgramParseError("REGISTER index must be between 0 and 7")
            return RegisterOperand(index)

        if tag == TAG_BOOLEAN:
            value = self.take("BOOLEAN payload")
            if value not in (0, 1):
                raise ProgramParseError("BOOLEAN payload must be 0 or 1")
            return BooleanOperand(bool(value))

        if tag == TAG_NULL:
            return NullOperand()

        raise ProgramParseError(f"unknown operand type tag: {tag}")


def parse_program(events: list[SymbolEvent] | tuple[SymbolEvent, ...]) -> Program:
    """Parse exactly one complete program from canonical symbol events.

    The parser intentionally ignores timestamps, durations, and silence.
    It returns a validated structural representation; it does not execute it.
    """
    symbols: list[int] = []
    for event in events:
        if not isinstance(event, SymbolEvent):
            raise TypeError("parse_program() requires SymbolEvent instances")
        symbols.append(event.symbol)

    reader = _Reader(symbols)
    if reader.take("PROGRAM_BEGIN") != PROGRAM_BEGIN:
        raise ProgramParseError("program must begin with PROGRAM_BEGIN")

    instructions: list[Instruction] = []
    while reader.peek() != PROGRAM_END:
        marker = reader.peek()
        if marker is None:
            raise ProgramParseError("incomplete program: missing PROGRAM_END")
        if marker == PROGRAM_BEGIN:
            raise ProgramParseError("programs cannot be nested")
        if marker != INSTRUCTION_BEGIN:
            raise ProgramParseError(f"expected INSTRUCTION_BEGIN, got symbol {marker}")
        instructions.append(_parse_instruction(reader))

    reader.take("PROGRAM_END")
    if reader.peek() is not None:
        raise ProgramParseError("unexpected symbols after PROGRAM_END")

    return Program(tuple(instructions))


def _parse_instruction(reader: _Reader) -> Instruction:
    reader.take("INSTRUCTION_BEGIN")
    opcode = reader.take("instruction opcode")
    if opcode not in ASSIGNED_OPCODES:
        raise ProgramParseError(f"unassigned or invalid opcode: {opcode}")

    operands: list[Operand] = []
    expect_operand = True

    while reader.peek() != INSTRUCTION_END:
        marker = reader.peek()
        if marker is None:
            raise ProgramParseError("incomplete instruction: missing INSTRUCTION_END")

        if expect_operand:
            if marker == OPERAND_SEPARATOR:
                raise ProgramParseError("unexpected OPERAND_SEPARATOR")
            operands.append(reader.operand())
            expect_operand = False
        else:
            if marker != OPERAND_SEPARATOR:
                raise ProgramParseError(
                    "operands must be separated by OPERAND_SEPARATOR"
                )
            reader.take("OPERAND_SEPARATOR")
            expect_operand = True

    if expect_operand and operands:
        raise ProgramParseError("missing operand after OPERAND_SEPARATOR")

    reader.take("INSTRUCTION_END")
    return Instruction(opcode, tuple(operands))
