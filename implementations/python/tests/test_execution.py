import pytest

from eightyeightinary import (
    Instruction, Program, RegisterOperand as R, UInt64Operand as U,
    VMExecutionError, VirtualMachine, decode_wav, encode_program,
    parse_program, write_wav,
)


def run_through_wav(program, path):
    write_wav(encode_program(program), path)
    parsed = parse_program(decode_wav(path))
    vm = VirtualMachine()
    return vm, vm.execute(parsed)


def test_load_add_halt_end_to_end_from_wav(tmp_path):
    program = Program((
        Instruction(2, (R(0), U(7))),
        Instruction(2, (R(1), U(5))),
        Instruction(6, (R(2), R(0), R(1))),
        Instruction(1, ()),
    ))
    vm, state = run_through_wav(program, tmp_path / "add.wav")
    assert state.registers[:3] == [7, 5, 12]
    assert state.halted
    assert len(vm.instruction_trace) == 4


def test_move_and_memory_round_trip(tmp_path):
    program = Program((
        Instruction(2, (R(0), U(42))),
        Instruction(3, (R(1), R(0))),
        Instruction(4, (U(12), R(1))),
        Instruction(5, (R(2), U(12))),
        Instruction(1, ()),
    ))
    _, state = run_through_wav(program, tmp_path / "memory.wav")
    assert state.registers[:3] == [42, 42, 42]
    assert state.memory[12] == 42


def test_jz_skips_instruction(tmp_path):
    program = Program((
        Instruction(2, (R(0), U(0))),
        Instruction(11, (R(0), U(3))),
        Instruction(2, (R(1), U(999))),
        Instruction(2, (R(1), U(88))),
        Instruction(1, ()),
    ))
    _, state = run_through_wav(program, tmp_path / "jz.wav")
    assert state.registers[1] == 88


def test_division_by_zero_is_runtime_error():
    program = Program((
        Instruction(2, (R(0), U(1))),
        Instruction(2, (R(1), U(0))),
        Instruction(9, (R(2), R(0), R(1))),
    ))
    with pytest.raises(VMExecutionError, match="DIV by zero"):
        VirtualMachine().execute(program)


def test_execution_step_limit_stops_infinite_loop():
    program = Program((Instruction(10, (U(0),)),))
    with pytest.raises(VMExecutionError, match="max_steps"):
        VirtualMachine().execute(program, max_steps=4)
