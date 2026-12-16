"""Generate a WAV file containing a tiny, structurally valid 88inary program."""

from eightyeightinary import Instruction, Program, encode_program, write_wav


program = Program((
    Instruction(opcode=0),  # NOP
    Instruction(opcode=0),  # NOP
))

symbols = encode_program(program)
output = write_wav(symbols, "first_program.wav")

print(f"Wrote {output} ({len(symbols)} 88inary symbols)")
print("This is a valid framed symbol stream; VM instruction execution is not implemented yet.")
