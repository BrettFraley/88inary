from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SymbolEvent:
    # Timestamp and duration units are provisional.
    symbol: int
    timestamp: float = 0.0
    duration: float = 0.0
    confidence: float | None = None
    source: str | None = None

    def __post_init__(self) -> None:
        if not 0 <= self.symbol <= 87:
            raise ValueError("symbol must be in the provisional range 0..87")
        if self.duration < 0:
            raise ValueError("duration cannot be negative")
        if self.confidence is not None and not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")
