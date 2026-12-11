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

#başlangıç değerini kopyalama ve değişkenleri bulmaya yarar
    def save_initial_state(self):
        self.start_memory = self.memory.copy()

    def get_modified_cells(self):
        # Başlangıçtan farklı olan adres ve değerleri döndürür
        return [(i, self.memory[i]) for i in range(256) if self.memory[i] != self.start_memory[i]]