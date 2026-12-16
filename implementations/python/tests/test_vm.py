import pytest

from eightyeightinary.events import SymbolEvent
from eightyeightinary.values import Value88
from eightyeightinary.vm import (
    MEMORY_SIZE,
    REGISTER_COUNT,
    WORD_MAX,
    MachineState,
    VirtualMachine,
)


def test_value88_accepts_valid_range():
    assert Value88(0).value == 0
    assert Value88(87).value == 87


def test_value88_rejects_out_of_range():
    with pytest.raises(ValueError):
        Value88(88)


def test_event_rejects_invalid_symbol():
    with pytest.raises(ValueError):
        SymbolEvent(symbol=88)


def test_machine_starts_with_zeroed_registers_and_memory():
    state = MachineState()

    assert len(state.registers) == REGISTER_COUNT
    assert state.registers == [0] * REGISTER_COUNT
    assert len(state.memory) == MEMORY_SIZE
    assert state.memory == [0] * MEMORY_SIZE
    assert state.instruction_pointer == 0
    assert state.halted is False


def test_register_read_and_write():
    state = MachineState()
    state.write_register(3, 123)

    assert state.read_register(3) == 123


def test_memory_read_and_write():
    state = MachineState()
    state.write_memory(12, 456)

    assert state.read_memory(12) == 456


@pytest.mark.parametrize("index", [-1, REGISTER_COUNT])
def test_register_index_out_of_range(index):
    with pytest.raises(IndexError):
        MachineState().read_register(index)


@pytest.mark.parametrize("address", [-1, MEMORY_SIZE])
def test_memory_address_out_of_range(address):
    with pytest.raises(IndexError):
        MachineState().read_memory(address)


@pytest.mark.parametrize("value", [-1, WORD_MAX + 1])
def test_register_rejects_values_outside_unsigned_word(value):
    with pytest.raises(ValueError):
        MachineState().write_register(0, value)


def test_register_rejects_boolean_values():
    with pytest.raises(TypeError):
        MachineState().write_register(0, True)


def test_instruction_pointer_advances_independently_of_memory_size():
    state = MachineState()
    state.advance_instruction_pointer(300)

    assert state.instruction_pointer == 300


def test_instruction_pointer_rejects_negative_increment():
    with pytest.raises(ValueError):
        MachineState().advance_instruction_pointer(-1)


def test_receiving_events_does_not_advance_instruction_pointer():
    vm = VirtualMachine()
    vm.receive_events([SymbolEvent(1), SymbolEvent(2)])

    assert vm.events_received == 2
    assert vm.state.instruction_pointer == 0
    assert [event.symbol for event in vm.trace] == [1, 2]


def test_vm_receives_one_event_at_a_time():
    vm = VirtualMachine()
    event = SymbolEvent(12)

    vm.receive_event(event)

    assert vm.events_received == 1
    assert vm.last_event is event


def test_vm_halt_stops_event_receiving():
    vm = VirtualMachine()
    vm.halt()
    vm.receive_events([SymbolEvent(1)])

    assert vm.events_received == 0
    assert vm.halted is True


def test_vm_cannot_receive_event_after_halt():
    vm = VirtualMachine()
    vm.halt()

    with pytest.raises(RuntimeError):
        vm.receive_event(SymbolEvent(1))
