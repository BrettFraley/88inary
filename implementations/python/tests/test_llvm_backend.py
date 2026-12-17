import shutil

import pytest

from eightyeightinary import (
    Instruction, Program, RegisterOperand as R, UInt64Operand as U,
    VMExecutionError, VirtualMachine,
)
from eightyeightinary.llvm_backend import generate_llvm_ir, run_native


pytestmark = pytest.mark.skipif(shutil.which("clang") is None, reason="Clang is required")


def test_native_backend_matches_reference_for_all_twelve_opcodes():
    program = Program((
        Instruction(0, ()),                         # NOP
        Instruction(2, (R(0), U(84))),             # LOAD
        Instruction(2, (R(1), U(2))),
        Instruction(3, (R(2), R(0))),              # MOVE
        Instruction(4, (U(10), R(2))),             # STORE
        Instruction(5, (R(3), U(10))),             # READ
        Instruction(6, (R(4), R(1), R(1))),        # ADD
        Instruction(7, (R(5), R(0), R(1))),        # SUB
        Instruction(8, (R(6), R(1), R(1))),        # MUL
        Instruction(9, (R(7), R(0), R(1))),        # DIV
        Instruction(11, (R(1), U(12))),            # JZ (not taken)
        Instruction(10, (U(12),)),                 # JUMP
        Instruction(1, ()),                        # HALT
    ))
    expected = VirtualMachine().execute(program)
    actual = run_native(program)
    assert actual.registers == expected.registers
    assert actual.memory == expected.memory
    assert actual.instruction_pointer == expected.instruction_pointer
    assert actual.halted is expected.halted


def test_native_jz_taken_branch_matches_reference():
    program = Program((
        Instruction(2, (R(0), U(0))),
        Instruction(11, (R(0), U(3))),
        Instruction(2, (R(1), U(999))),
        Instruction(2, (R(1), U(88))),
        Instruction(1, ()),
    ))
    expected = VirtualMachine().execute(program)
    actual = run_native(program)
    assert actual.registers == expected.registers
    assert actual.instruction_pointer == expected.instruction_pointer
    assert actual.halted


@pytest.mark.parametrize(
    "program, message",
    [
        (Program((Instruction(2, (R(0), U((1 << 64) - 1))), Instruction(2, (R(1), U(1))), Instruction(6, (R(2), R(0), R(1))))),
         "arithmetic result exceeds UINT64 range"),
        (Program((Instruction(2, (R(0), U(0))), Instruction(2, (R(1), U(1))), Instruction(7, (R(2), R(0), R(1))))),
         "SUB would underflow unsigned 64-bit value"),
        (Program((Instruction(2, (R(0), U(1))), Instruction(2, (R(1), U(0))), Instruction(9, (R(2), R(0), R(1))))),
         "DIV by zero"),
        (Program((Instruction(10, (U(0),)),)),
         "max_steps"),
    ],
)
def test_native_runtime_errors_match_reference(program, message):
    with pytest.raises(VMExecutionError, match=message):
        VirtualMachine().execute(program, max_steps=5 if "max_steps" in message else 100_000)
    with pytest.raises(VMExecutionError, match=message):
        run_native(program, max_steps=5 if "max_steps" in message else 100_000)


def test_ir_generation_rejects_invalid_program_before_compilation():
    malformed = Program((Instruction(6, (R(0), U(7), R(1))),))
    with pytest.raises(VMExecutionError, match="left input must be a REGISTER"):
        generate_llvm_ir(malformed)


def test_native_backend_accepts_empty_program():
    state = run_native(Program(()))
    assert state.registers == [0] * 8
    assert state.memory == [0] * 256
    assert state.instruction_pointer == 0
    assert not state.halted
