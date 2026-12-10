class CPU:
    def __init__(self, memory):
        self.registers = [0] * 16
        self.pc = 0
        self.ir = 0
        self.memory = memory


    def step(self):
        pass
    
