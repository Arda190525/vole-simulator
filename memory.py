#sınıf ve başlangıç listeleri
class Memory:
    def __init__(self):
        self.memory = [0] * 256
        self.start_memory = [0] * 256

#okuma ve yazma metotları
    def read(self, address):
        return self.memory[address & 0xFF]

    def write(self, address, value):
        self.memory[address & 0xFF] = value & 0xFF
    