import struct

import pytest

from eightyeightinary import (
    Instruction, MidiError, Program, RegisterOperand as R, SymbolEvent,
    UInt64Operand as U, VirtualMachine, encode_program, midi_note_for_symbol,
    parse_program, read_midi, symbol_for_midi_note, write_midi,
)


def test_note_mapping_endpoints():
    assert midi_note_for_symbol(0) == 21
    assert midi_note_for_symbol(87) == 108
    assert symbol_for_midi_note(21) == 0
    assert symbol_for_midi_note(108) == 87


@pytest.mark.parametrize("symbol", [-1, 88, True, 1.5])
def test_invalid_symbol_mapping(symbol):
    with pytest.raises(ValueError):
        midi_note_for_symbol(symbol)


def test_midi_round_trip_preserves_symbols_and_timing(tmp_path):
    source = [SymbolEvent(0), SymbolEvent(43), SymbolEvent(87)]
    path = write_midi(source, tmp_path / "sequence.mid")
    recovered = read_midi(path)

    assert [event.symbol for event in recovered] == [0, 43, 87]
    assert recovered[0].timestamp == pytest.approx(0.0)
    assert recovered[0].duration == pytest.approx(0.25)
    assert recovered[1].timestamp == pytest.approx(0.30)
    assert recovered[1].duration == pytest.approx(0.25)


def test_midi_program_round_trip_executes_same_program(tmp_path):
    program = Program((
        Instruction(2, (R(0), U(7))),
        Instruction(2, (R(1), U(5))),
        Instruction(6, (R(2), R(0), R(1))),
        Instruction(1, ()),
    ))
    path = write_midi(encode_program(program), tmp_path / "add.mid")
    recovered = parse_program(read_midi(path))
    state = VirtualMachine().execute(recovered)
    assert state.registers[2] == 12
    assert state.halted


def test_rejects_non_type_zero_file(tmp_path):
    path = write_midi([0], tmp_path / "valid.mid")
    raw = bytearray(path.read_bytes())
    struct.pack_into(">H", raw, 8, 1)
    path.write_bytes(raw)
    with pytest.raises(MidiError, match="Type 0"):
        read_midi(path)


def test_rejects_out_of_range_pitched_note(tmp_path):
    path = write_midi([0], tmp_path / "valid.mid")
    raw = bytearray(path.read_bytes())
    # The first note-on follows the 4-byte tempo meta event and its delta.
    note_on = raw.index(b"\x90\x15\x5a")
    raw[note_on + 1] = 109
    path.write_bytes(raw)
    with pytest.raises(MidiError, match="21..108"):
        read_midi(path)


def test_rejects_truncated_file(tmp_path):
    path = tmp_path / "short.mid"
    path.write_bytes(b"MThd")
    with pytest.raises(MidiError):
        read_midi(path)
