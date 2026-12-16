from eightyeightinary.encoding import encode_program
from eightyeightinary.events import SymbolEvent
from eightyeightinary.parser import (
    BooleanOperand,
    Float64Operand,
    Instruction,
    NullOperand,
    Program,
    RegisterOperand,
    SymbolOperand,
    TextOperand,
    UInt64Operand,
    parse_program,
)


def test_encode_parse_round_trip_typed_operands():
    original = Program((
        Instruction(2, (
            RegisterOperand(1),
            UInt64Operand(2**64 - 1),
            Float64Operand(3.125),
            TextOperand("hello 🎹"),
            SymbolOperand(87),
            BooleanOperand(True),
            NullOperand(),
        )),
    ))

    symbols = encode_program(original)
    decoded = parse_program([SymbolEvent(symbol) for symbol in symbols])
    assert decoded == original


def test_encode_empty_program():
    assert encode_program(Program(())) == (24, 25)
