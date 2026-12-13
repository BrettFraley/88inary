from dataclasses import dataclass, field
from .events import SymbolEvent


@dataclass
class VirtualMachine:
    # Minimal event consumer; instruction semantics are not assigned yet.
    events_seen: int = 0
    last_event: SymbolEvent | None = None
    halted: bool = False
    trace: list[SymbolEvent] = field(default_factory=list)

    def consume(self, event: SymbolEvent) -> None:
        if self.halted:
            raise RuntimeError("cannot consume events after the VM has halted")
        self.last_event = event
        self.events_seen += 1
        self.trace.append(event)

    def run(self, events) -> None:
        for event in events:
            self.consume(event)
            if self.halted:
                break
