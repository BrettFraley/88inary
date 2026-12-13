# Python Reference VM

This directory contains the first experimental host implementation of 88inary. The goal is to make machine semantics easy to inspect and test. It is not yet an audio listener or a complete language runtime.

## Setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
python -m 88inary
```

## Current scaffold

- `events.py`: canonical event data type.
- `values.py`: bounded 88-symbol value helper.
- `vm.py`: minimal event-consuming VM loop.
- `__main__.py`: smoke-test entry point.

The symbol range and event structure are provisional and may change with the specification.
