from dataclasses import dataclass, field

from .events import SymbolEvent


WORD_BITS = 64
WORD_MAX = (1 << WORD_BITS) - 1
REGISTER_COUNT = 8
MEMORY_SIZE = 256


def _validate_word(value: int, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{label} must be an integer")
    if not 0 <= value <= WORD_MAX:
        raise ValueError(f"{label} must be between 0 and {WORD_MAX}")


@dataclass
class MachineState:
    """Mutable state owned by one running 88inary virtual machine.

    The initial register and memory sizes are implementation defaults, not
    permanent language requirements. Values use an unsigned 64-bit host model
    for this first reference implementation.
    """

    registers: list[int] = field(
        default_factory=lambda: [0] * REGISTER_COUNT
    )
    memory: list[int] = field(default_factory=lambda: [0] * MEMORY_SIZE)
    instruction_pointer: int = 0
    halted: bool = False

    def __post_init__(self) -> None:
        if len(self.registers) != REGISTER_COUNT:
            raise ValueError(f"machine requires exactly {REGISTER_COUNT} registers")
        if len(self.memory) != MEMORY_SIZE:
            raise ValueError(f"machine requires exactly {MEMORY_SIZE} memory cells")
        for value in self.registers:
            _validate_word(value, "register value")
        for value in self.memory:
            _validate_word(value, "memory value")
        self._validate_instruction_pointer(self.instruction_pointer)

    @staticmethod
    def _validate_index(index: int, limit: int, label: str) -> None:
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError(f"{label} must be an integer")
        if not 0 <= index < limit:
            raise IndexError(f"{label} out of range: {index}")

    @staticmethod
    def _validate_instruction_pointer(pointer: int) -> None:
        if isinstance(pointer, bool) or not isinstance(pointer, int):
            raise TypeError("instruction pointer must be an integer")
        if pointer < 0:
            raise ValueError("instruction pointer cannot be negative")

    @classmethod
    def _validate_address(cls, address: int) -> None:
        cls._validate_index(address, MEMORY_SIZE, "memory address")

    def read_register(self, index: int) -> int:
        self._validate_index(index, REGISTER_COUNT, "register")
        return self.registers[index]

    def write_register(self, index: int, value: int) -> None:
        self._validate_index(index, REGISTER_COUNT, "register")
        _validate_word(value, "register value")
        self.registers[index] = value

    def read_memory(self, address: int) -> int:
        self._validate_address(address)
        return self.memory[address]

    def write_memory(self, address: int, value: int) -> None:
        self._validate_address(address)
        _validate_word(value, "memory value")
        self.memory[address] = value

    def advance_instruction_pointer(self, amount: int = 1) -> None:
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError("instruction pointer increment must be an integer")
        if amount < 0:
            raise ValueError("instruction pointer cannot advance by a negative amount")
        self.instruction_pointer += amount


@dataclass
class VirtualMachine:
    """Owns machine state and receives canonical symbol events.

    Event recognition and instruction decoding are separate stages. Receiving
    an event does not execute an instruction or advance the instruction pointer.
    """

    state: MachineState = field(default_factory=MachineState)
    events_received: int = 0
    last_event: SymbolEvent | None = None
    trace: list[SymbolEvent] = field(default_factory=list)

    @property
    def halted(self) -> bool:
        return self.state.halted

    def receive_event(self, event: SymbolEvent) -> None:
        """Accept one canonical event from any input adapter."""
        if self.state.halted:
            raise RuntimeError("cannot receive events after the VM has halted")
        if not isinstance(event, SymbolEvent):
            raise TypeError("receive_event() requires a SymbolEvent")

        self.last_event = event
        self.trace.append(event)
        self.events_received += 1

    def consume(self, event: SymbolEvent) -> None:
        """Compatibility alias for receive_event()."""
        self.receive_event(event)

    def receive_events(self, events) -> None:
        """Accept events in order until the stream ends or the VM halts."""
        for event in events:
            if self.state.halted:
                break
            self.receive_event(event)

    def halt(self) -> None:
        """Place the machine in its halted state."""
        self.state.halted = True
