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

    def _disassemble(self, op, r, x, y):
        if op == 1: return f"LOAD R{r:X} <- M[{x:X}{y:X}]"
        if op == 2: return f"LOAD R{r:X} <- {x:X}{y:X}"
        if op == 3: return f"STORE M[{x:X}{y:X}] <- R{r:X}"
        if op == 4: return f"MOVE R{y:X} <- R{x:X}"
        if op == 5: return f"ADD R{r:X} <- R{x:X} + R{y:X} (signed)"
        if op == 6: return f"ADD R{r:X} <- R{x:X} + R{y:X} (float8)"
        if op == 7: return f"OR R{r:X} <- R{x:X} OR R{y:X}"
        if op == 8: return f"AND R{r:X} <- R{x:X} AND R{y:X}"
        if op == 9: return f"XOR R{r:X} <- R{x:X} XOR R{y:X}"
        if op == 10: return f"ROTATE R{r:X} right {y:X}"
        if op == 11: return f"JUMP if R{r:X} == R0 to {x:X}{y:X}"
        if op == 12: return "HALT"
        if op == 13: return f"LOAD R{r:X} <- M[R{y:X}]"
        if op == 14: return f"STORE M[R{y:X}] <- R{r:X}"
        if op == 15:
            modes = ["hex", "signed decimal", "ASCII", "float"]
            return f"OUTPUT R{r:X} as {modes[y] if y < 4 else 'invalid mode'}"
        return f"INVALID OPCODE {op:X}"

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
            opcode = (self.ir >> 12) & 0xF
            r = (self.ir >> 8) & 0xF
            x = (self.ir >> 4) & 0xF
            y = self.ir & 0xF
            xy = self.ir & 0xFF


            if opcode == 0:
                self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
            elif opcode == 1:
                self.registers[r] = self.memory.read(xy)
            elif opcode == 2:
                self.registers[r] = xy
            elif opcode == 3:
                self.memory.write(xy, self.registers[r])
            elif opcode == 4:
                if r != 0:
                    self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
                else:
                    self.registers[y] = self.registers[x]
            elif opcode == 5:
                total = signed8(self.registers[x]) + signed8(self.registers[y])
                if total < -128 or total > 127:
                    overflow_note = f" OVERFLOW ({total})"
                self.registers[r] = total & 0xFF
            elif opcode == 6:
                self.registers[r] = add_float8(self.registers[x], self.registers[y])
            elif opcode == 7:
                self.registers[r] = self.registers[x] | self.registers[y]
            elif opcode == 8:
                self.registers[r] = self.registers[x] & self.registers[y]
            elif opcode == 9:
                self.registers[r] = self.registers[x] ^ self.registers[y]


