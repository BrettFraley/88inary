"""Generate, decode, parse, and execute several small 88inary programs."""
from pathlib import Path

from eightyeightinary import (
    Instruction, Program, RegisterOperand as R, UInt64Operand as U,
    decode_wav, encode_program, parse_program, VirtualMachine, write_wav,
)

OUTPUT = Path("generated_programs")
OUTPUT.mkdir(exist_ok=True)

PROGRAMS = {
    "hello_nop": Program((
        Instruction(0, ()), Instruction(0, ()), Instruction(1, ()),
    )),
    "add_two_numbers": Program((
        Instruction(2, (R(0), U(7))),
        Instruction(2, (R(1), U(5))),
        Instruction(6, (R(2), R(0), R(1))),
        Instruction(1, ()),
    )),
    "memory_round_trip": Program((
        Instruction(2, (R(0), U(42))),
        Instruction(4, (U(12), R(0))),
        Instruction(5, (R(1), U(12))),
        Instruction(1, ()),
    )),
    "conditional_jump": Program((
        Instruction(2, (R(0), U(0))),
        Instruction(11, (R(0), U(3))),
        Instruction(2, (R(1), U(999))),
        Instruction(2, (R(1), U(88))),
        Instruction(1, ()),
    )),
}


def main():
    for name, program in PROGRAMS.items():
        path = OUTPUT / f"{name}.wav"
        write_wav(encode_program(program), path)
        events = decode_wav(path)
        recovered = parse_program(events)
        vm = VirtualMachine()
        state = vm.execute(recovered)
        print(f"\n{name}:")
        print(f"  symbols decoded: {len(events)}")
        print(f"  instructions parsed: {len(recovered.instructions)}")
        print(f"  instructions executed: {len(vm.instruction_trace)}")
        print(f"  registers: {state.registers}")
        print(f"  memory[12]: {state.memory[12]}")
        print(f"  halted: {state.halted}")


if __name__ == "__main__":
    main()
