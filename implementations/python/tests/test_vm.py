import pytest

from 88inary.events import SymbolEvent
from 88inary.values import Value88
from 88inary.vm import VirtualMachine


def test_value88_accepts_valid_range():
    assert Value88(0).value == 0
    assert Value88(87).value == 87


def test_value88_rejects_out_of_range():
    with pytest.raises(ValueError):
        Value88(88)


def test_event_rejects_invalid_symbol():
    with pytest.raises(ValueError):
        SymbolEvent(symbol=88)


def test_vm_consumes_events_in_order():
    vm = VirtualMachine()
    events = [SymbolEvent(1), SymbolEvent(2)]
    vm.run(events)
    assert vm.events_seen == 2
    assert [event.symbol for event in vm.trace] == [1, 2]
