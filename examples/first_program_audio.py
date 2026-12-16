"""Generate, play, or record a tiny 88inary program's audio."""

import argparse
from pathlib import Path

from eightyeightinary import (
    Instruction,
    Program,
    encode_program,
    listen,
    play,
    write_wav,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true", help="play the program")
    parser.add_argument(
        "--listen",
        type=float,
        metavar="SECONDS",
        help="record raw microphone PCM for the requested number of seconds",
    )
    args = parser.parse_args()

    program = Program((
        Instruction(0, ()),  # NOP
        Instruction(0, ()),  # NOP
    ))
    symbols = encode_program(program)

    output = write_wav(symbols, "first_program.wav")
    print(f"Wrote {output} ({len(symbols)} 88inary symbols)")

    if args.play:
        play(symbols)
    if args.listen is not None:
        recording = listen(args.listen)
        Path("recording.pcm").write_bytes(recording)
        print(f"Wrote recording.pcm ({len(recording)} bytes)")

    print("This is a valid framed symbol stream; VM instruction execution is not implemented yet.")
    

if __name__ == "__main__":
    main()
