from dataclasses import dataclass, field
from memory import Memory
from float8 import add_float8, to_python_float, Float8Error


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
    
