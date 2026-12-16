"""Initial executable 88inary virtual machine."""
from dataclasses import dataclass, field
from .events import SymbolEvent
from .parser import Instruction, Program, RegisterOperand, UInt64Operand

WORD_BITS = 64
WORD_MAX = (1 << WORD_BITS) - 1
REGISTER_COUNT = 8
MEMORY_SIZE = 256

OP_NOP, OP_HALT, OP_LOAD, OP_MOVE = 0, 1, 2, 3
OP_STORE, OP_READ, OP_ADD, OP_SUB = 4, 5, 6, 7
OP_MUL, OP_DIV, OP_JUMP, OP_JZ = 8, 9, 10, 11


class VMExecutionError(RuntimeError):
    """Raised when a parsed program cannot execute."""


def _validate_word(value: int, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{label} must be an integer")
    if not 0 <= value <= WORD_MAX:
        raise ValueError(f"{label} must be between 0 and {WORD_MAX}")


@dataclass
class MachineState:
    registers: list[int] = field(default_factory=lambda: [0] * REGISTER_COUNT)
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
    state: MachineState = field(default_factory=MachineState)
    events_received: int = 0
    last_event: SymbolEvent | None = None
    trace: list[SymbolEvent] = field(default_factory=list)
    instruction_trace: list[tuple[int, Instruction]] = field(default_factory=list)

    @property
    def halted(self) -> bool:
        return self.state.halted

    def receive_event(self, event: SymbolEvent) -> None:
        if self.state.halted:
            raise RuntimeError("cannot receive events after the VM has halted")
        if not isinstance(event, SymbolEvent):
            raise TypeError("receive_event() requires a SymbolEvent")
        self.last_event = event
        self.trace.append(event)
        self.events_received += 1

    def consume(self, event: SymbolEvent) -> None:
        self.receive_event(event)

    def receive_events(self, events) -> None:
        for event in events:
            if self.state.halted:
                break
            self.receive_event(event)

    def halt(self) -> None:
        self.state.halted = True

    @staticmethod
    def _operands(instruction: Instruction, count: int):
        if len(instruction.operands) != count:
            raise VMExecutionError(
                f"opcode {instruction.opcode} expects {count} operands; got {len(instruction.operands)}"
            )
        return instruction.operands

    @staticmethod
    def _reg(operand, label: str) -> int:
        if not isinstance(operand, RegisterOperand):
            raise VMExecutionError(f"{label} must be a REGISTER operand")
        if isinstance(operand.index, bool) or not isinstance(operand.index, int):
            raise VMExecutionError(f"{label} has an invalid register index")
        if not 0 <= operand.index < REGISTER_COUNT:
            raise VMExecutionError(f"{label} register index is out of range")
        return operand.index

    @staticmethod
    def _uint(operand, label: str) -> int:
        if not isinstance(operand, UInt64Operand):
            raise VMExecutionError(f"{label} must be a UINT64 operand")
        try:
            _validate_word(operand.value, label)
        except (TypeError, ValueError) as exc:
            raise VMExecutionError(str(exc)) from exc
        return operand.value

    def _validate_instruction(self, instruction: Instruction, program_size: int) -> None:
        """Validate static operand contracts before any instruction can mutate state."""
        if not isinstance(instruction.opcode, int) or isinstance(instruction.opcode, bool):
            raise VMExecutionError("instruction opcode must be an integer")
        op = instruction.opcode

        if op in (OP_NOP, OP_HALT):
            self._operands(instruction, 0)
        elif op == OP_LOAD:
            dst, value = self._operands(instruction, 2)
            self._reg(dst, "LOAD destination")
            self._uint(value, "LOAD immediate")
        elif op == OP_MOVE:
            dst, src = self._operands(instruction, 2)
            self._reg(dst, "MOVE destination")
            self._reg(src, "MOVE source")
        elif op == OP_STORE:
            address, src = self._operands(instruction, 2)
            address = self._uint(address, "STORE address")
            self._reg(src, "STORE source")
            if address >= MEMORY_SIZE:
                raise VMExecutionError("STORE address is outside VM memory")
        elif op == OP_READ:
            dst, address = self._operands(instruction, 2)
            self._reg(dst, "READ destination")
            address = self._uint(address, "READ address")
            if address >= MEMORY_SIZE:
                raise VMExecutionError("READ address is outside VM memory")
        elif op in (OP_ADD, OP_SUB, OP_MUL, OP_DIV):
            dst, left, right = self._operands(instruction, 3)
            self._reg(dst, "arithmetic destination")
            self._reg(left, "left input")
            self._reg(right, "right input")
        elif op == OP_JUMP:
            (target_operand,) = self._operands(instruction, 1)
            target = self._uint(target_operand, "JUMP target")
            if target > program_size:
                raise VMExecutionError("JUMP target is beyond program end")
        elif op == OP_JZ:
            test, target_operand = self._operands(instruction, 2)
            self._reg(test, "JZ test")
            target = self._uint(target_operand, "JZ target")
            if target > program_size:
                raise VMExecutionError("JZ target is beyond program end")
        else:
            raise VMExecutionError(f"unsupported opcode: {op}")

    def execute(self, program: Program, *, max_steps: int = 100_000) -> MachineState:
        """Execute a parsed program using the v0.1 operand contracts."""
        if not isinstance(program, Program):
            raise TypeError("execute() requires a parsed Program")
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
            raise ValueError("max_steps must be a positive integer")
        count, steps = len(program.instructions), 0
        # The complete instruction list is checked before the first state change.
        for instruction in program.instructions:
            self._validate_instruction(instruction, count)

        while not self.state.halted and self.state.instruction_pointer < count:
            if steps >= max_steps:
                raise VMExecutionError(f"execution exceeded max_steps={max_steps}")
            ip = self.state.instruction_pointer
            ins = program.instructions[ip]
            op = ins.opcode
            args = ins.operands
            next_ip = ip + 1

            if op == OP_NOP:
                self._operands(ins, 0)
            elif op == OP_HALT:
                self._operands(ins, 0)
                self.state.halted = True
            elif op == OP_LOAD:
                dst, value = self._operands(ins, 2)
                self.state.write_register(self._reg(dst, "LOAD destination"),
                                          self._uint(value, "LOAD immediate"))
            elif op == OP_MOVE:
                dst, src = self._operands(ins, 2)
                self.state.write_register(self._reg(dst, "MOVE destination"),
                                          self.state.read_register(self._reg(src, "MOVE source")))
            elif op == OP_STORE:
                address, src = self._operands(ins, 2)
                self.state.write_memory(self._uint(address, "STORE address"),
                                        self.state.read_register(self._reg(src, "STORE source")))
            elif op == OP_READ:
                dst, address = self._operands(ins, 2)
                self.state.write_register(self._reg(dst, "READ destination"),
                                          self.state.read_memory(self._uint(address, "READ address")))
            elif op in (OP_ADD, OP_SUB, OP_MUL, OP_DIV):
                dst, left, right = self._operands(ins, 3)
                a = self.state.read_register(self._reg(left, "left input"))
                b = self.state.read_register(self._reg(right, "right input"))
                if op == OP_ADD:
                    result = a + b
                elif op == OP_SUB:
                    if b > a:
                        raise VMExecutionError("SUB would underflow unsigned 64-bit value")
                    result = a - b
                elif op == OP_MUL:
                    result = a * b
                else:
                    if b == 0:
                        raise VMExecutionError("DIV by zero")
                    result = a // b
                if result > WORD_MAX:
                    raise VMExecutionError("arithmetic result exceeds UINT64 range")
                self.state.write_register(self._reg(dst, "destination"), result)
            elif op == OP_JUMP:
                (target_operand,) = self._operands(ins, 1)
                target = self._uint(target_operand, "JUMP target")
                if target > count:
                    raise VMExecutionError("JUMP target is beyond program end")
                next_ip = target
            elif op == OP_JZ:
                test, target_operand = self._operands(ins, 2)
                target = self._uint(target_operand, "JZ target")
                if target > count:
                    raise VMExecutionError("JZ target is beyond program end")
                if self.state.read_register(self._reg(test, "JZ test")) == 0:
                    next_ip = target
            else:
                raise VMExecutionError(f"unsupported opcode: {op}")

            self.instruction_trace.append((ip, ins))
            steps += 1
            self.state.instruction_pointer = next_ip
        return self.state
