from dataclasses import dataclass, field

from .events import SymbolEvent


@dataclass
class VirtualMachine:
    """Incremental consumer for the canonical 88inary event stream.

    Instruction framing and opcode semantics are deliberately not implemented
    yet; the specification does not assign permanent opcodes.
    """

    events_seen: int = 0
    program_counter: int = 0
    last_event: SymbolEvent | None = None
    halted: bool = False
    trace: list[SymbolEvent] = field(default_factory=list)

    def step(self, event: SymbolEvent) -> None:
        """Consume one canonical event and advance the event-stream position."""
        if self.halted:
            raise RuntimeError("cannot step a halted VM")
        if not isinstance(event, SymbolEvent):
            raise TypeError("step() requires a SymbolEvent")

        self.last_event = event
        self.trace.append(event)
        self.events_seen += 1
        self.program_counter += 1

    def consume(self, event: SymbolEvent) -> None:
        """Compatibility alias for step()."""
        self.step(event)

    def run(self, events) -> None:
        """Consume events in order until the stream ends or the VM is halted."""
        for event in events:
            if self.halted:
                break
            self.step(event)

    def halt(self) -> None:
        """Stop subsequent event processing."""
        self.halted = True
