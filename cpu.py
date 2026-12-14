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
        if op == 1: return f"LOAD R{r:X} <- [{x:X}{y:X}]"
        if op == 2: return f"LOAD R{r:X} <- {x:X}{y:X}"
        if op == 3: return f"STORE [{x:X}{y:X}] <- R{r:X}"
        if op == 4: return f"MOVE R{y:X} <- R{x:X}"
        if op == 5: return f"ADD R{r:X} <- R{x:X} + R{y:X}"
        if op == 6: return f"ADD R{r:X} <- R{x:X} + R{y:X} (float8)"
        if op == 7: return f"OR R{r:X} <- R{x:X} OR R{y:X}"
        if op == 8: return f"AND R{r:X} <- R{x:X} AND R{y:X}"
        if op == 9: return f"XOR R{r:X} <- R{x:X} XOR R{y:X}"
        if op == 10: return f"ROTATE R{r:X} right {y:X}"
        if op == 11: return f"JUMP if R{r:X} == R0 to {x:X}{y:X}"
        if op == 12: return "HALT"
        if op == 13: return f"LOAD R{r:X} <- [R{y:X}]"
        if op == 14: return f"STORE [R{y:X}] <- R{r:X}"
        if op == 15:
            modes = ["hex", "signed", "ASCII", "float"]
            return f"OUT R{r:X} as {modes[y] if y < 4 else 'invalid mode'}"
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

            before_regs = self.registers.copy()
            before_mem = self.memory.memory.copy()
            description = self._disassemble(opcode, r, x, y)
            overflow_note = ""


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
                try:
                    self.registers[r] = add_float8(self.registers[x], self.registers[y])
                except Float8Error as exc:
                    self._stop(str(exc), instruction_pc)
            
            elif opcode == 7:
                self.registers[r] = self.registers[x] | self.registers[y]
            elif opcode == 8:
                self.registers[r] = self.registers[x] & self.registers[y]
            elif opcode == 9:
                self.registers[r] = self.registers[x] ^ self.registers[y]

            elif opcode == 10:
                if x != 0:
                    self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
                else:
                    value = self.registers[r]
                    for _ in range(y):
                        value = ((value >> 1) | ((value & 1) << 7)) & 0xFF
                    self.registers[r] = value
            elif opcode == 11:
                if r == 0 or self.registers[r] == self.registers[0]:
                    self.pc = xy
            elif opcode == 12:
                self._stop("HALT", instruction_pc)
            elif opcode == 13:
                if x != 0:
                    self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
                else:
                    self.registers[r] = self.memory.read(self.registers[y])
            elif opcode == 14:
                if x != 0:
                    self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
                else:
                    self.memory.write(self.registers[y], self.registers[r])
            elif opcode == 15:
                if x != 0 or y > 3:
                    self._stop(f"INVALID INSTRUCTION at PC={instruction_pc:02X}", instruction_pc)
                else:
                    value = self.registers[r]
                    if y == 0:
                        rendered = hex8(value)
                    elif y == 1:
                        rendered = str(signed8(value))
                    elif y == 2:
                        rendered = chr(value)
                    else:
                        rendered = str(to_python_float(value))
                    self.outputs.append(rendered)


            if trace:
                changes = []
                if not self.halted and opcode in (1, 2, 5, 6, 7, 8, 9, 10, 13):
                    changes.append(f"R{r:X}={self.registers[r]:02X}")
                elif not self.halted and opcode == 4:
                    changes.append(f"R{y:X}={self.registers[y]:02X}")
                elif not self.halted and opcode == 3:
                    changes.append(f"[{xy:02X}]={self.registers[r]:02X}")
                elif not self.halted and opcode == 15:
                    changes.append(f"output: {rendered}")
                elif not self.halted and opcode == 14:
                    changes.append(f"[{self.registers[y]:02X}]={self.registers[r]:02X}")
                if overflow_note:
                    changes.append(overflow_note.strip())
                self.trace_lines.append(
                    f"{self.steps:6d} {instruction_pc:02X} {self.ir:04X}  "
                    f"{description:<23}{', '.join(changes)}".rstrip()
                )
        return self


    