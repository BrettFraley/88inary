from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Value88:
    # A value in the provisional 88-state domain (0 through 87).
    value: int

    def __post_init__(self) -> None:
        if isinstance(self.value, bool) or not isinstance(self.value, int):
            raise TypeError("Value88 requires an integer")
        if not 0 <= self.value <= 87:
            raise ValueError("Value88 must be in the range 0..87")
