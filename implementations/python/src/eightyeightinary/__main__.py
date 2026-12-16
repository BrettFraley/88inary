from .events import SymbolEvent
from .vm import VirtualMachine


def main() -> None:
    vm = VirtualMachine()
    vm.run([
        SymbolEvent(symbol=12, timestamp=0.0, duration=0.25, source="demo"),
        SymbolEvent(symbol=42, timestamp=0.25, duration=0.25, source="demo"),
        SymbolEvent(symbol=7, timestamp=0.50, duration=0.25, source="demo"),
    ])
    print(
        "88inary VM scaffold: "
        f"consumed {vm.events_seen} events; "
        f"program counter={vm.program_counter}"
    )


if __name__ == "__main__":
    main()
