import pytest

from eightyeightinary.events import SymbolEvent
from eightyeightinary.values import Value88
from eightyeightinary.vm import VirtualMachine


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
    assert vm.program_counter == 2
    assert [event.symbol for event in vm.trace] == [1, 2]


def test_vm_steps_one_event_at_a_time():
    vm = VirtualMachine()
    event = SymbolEvent(12)

    vm.step(event)

    assert vm.events_seen == 1
    assert vm.program_counter == 1
    assert vm.last_event is event


def test_vm_halt_stops_run():
    vm = VirtualMachine()
    vm.halt()
    vm.run([SymbolEvent(1)])

    assert vm.events_seen == 0
    assert vm.halted is True


def test_vm_cannot_step_after_halt():
    vm = VirtualMachine()
    vm.halt()

    with pytest.raises(RuntimeError):
        vm.step(SymbolEvent(1))
