from dataclasses import dataclass, field
from memory import Memory
#from float8 import add_float8, to_python_float, Float8Error


def signed8(value: int) -> int:
    value &= 0xFF
    return value - 256 if value & 0x80 else value


def hex8(value: int) -> str:
    return f"{value & 0xFF:02X}"


@dataclass
class CPU:
    memory: Memory
    registers: list = field(default_factory=lambda: [0] * 16)
    pc: int = 0
    ir: int = 0
    outputs: list = field(default_factory=list)
    trace_lines: list = field(default_factory=list)
    halted: bool = False
    stop_reason: str = ""
    stop_pc: int = 0
    steps: int = 0
    max_steps: int = 1000

    def _stop(self, reason, address):
        self.halted = True
        self.stop_reason = reason
        self.stop_pc = address & 0xFF

    def run(self, start=0, trace=False):
        self.pc = start & 0xFF
        while not self.halted:
            if self.steps >= self.max_steps:
                self._stop("STEP LIMIT REACHED", self.pc)
                break

            instruction_pc = self.pc
            high = self.memory.read(self.pc)
            low = self.memory.read(self.pc + 1)
            self.ir = (high << 8) | low
            self.pc = (self.pc + 2) & 0xFF
            self.steps += 1
