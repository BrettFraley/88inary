# Python Reference VM

This directory contains the first experimental host implementation of 88inary. The goal is to make machine semantics easy to inspect and test. It is not yet an audio listener or a complete language runtime.

## Setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
python -m eightyeightinary
```

## Current scaffold

- `events.py`: canonical event data type.
- `values.py`: bounded 88-symbol value helper.
- `vm.py`: machine state, register and memory access, instruction pointer, halt state, and canonical event intake.
- `__main__.py`: smoke-test entry point.

The Python import package is named `eightyeightinary` because Python module names cannot begin with a digit. The language and repository remain named 88inary.

The initial Python VM uses eight general-purpose 64-bit registers and 256 memory cells as experimental implementation defaults. These sizes are not yet permanent language requirements. Receiving symbol events does not advance the instruction pointer; instruction decoding and execution will be added as separate stages.

Instruction framing and opcode semantics are intentionally not assigned yet; see `../../specification/instruction-set.md`.
