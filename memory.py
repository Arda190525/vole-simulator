import string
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
    #dosyadan programı okuma ve hatalı satırları yakalama metodu
    def load_from_file(self, filename):
        error_lines = []
        valid_entries = []
        def is_hex(s): return all(c in string.hexdigits for c in s)
        try:
            #dosyayı satır satır okur
            with open(filename, "r", encoding="utf-8-sig") as file:
                for line_num, raw_line in enumerate(file, start=1):
                    #yorum kısmını (;) ve boşlukları temizler
                    clean_line = raw_line.split(";")[0].strip()
                    if not clean_line:
                        continue

                    #adres ve değer olarak ikiye böler
                    parts = clean_line.split(":")
                    if len(parts) != 2:
                        error_lines.append(line_num)
                        continue

                    addr_str = parts[0].strip()
                    val_str = parts[1].strip()
                    if not is_hex(addr_str) or not is_hex(val_str):
                        error_lines.append(line_num)
                        continue
                    #onaltılık (hex) ve boyut kontrolü yapar
                    try:
                        addr = int(addr_str, 16)
                        val = int(val_str, 16)
                        if (
                            len(addr_str) != 2
                            or len(val_str) not in (2, 4)
                            or (addr == 0xFF and len(val_str) == 4)
                        ):
                            error_lines.append(line_num)
                        else:
                            valid_entries.append((addr, val_str))
                    except ValueError:
                        error_lines.append(line_num)
        except (OSError, UnicodeDecodeError):
            print(f"Dosya açilamadi veya okunamadi: {filename}")
            return False
        #hata varsa satır numaralarını yazdırır ve çalıştırmayı durdurur
        if error_lines:
            print(f"Error on lines: {error_lines}")
            return False

        #hatasız verileri belleğe yazar
        for addr, val_str in valid_entries:
            self.write(addr, int(val_str[:2], 16))
            if len(val_str) == 4:
                self.write(addr + 1, int(val_str[2:], 16))

        #başlangıç durumunu kaydeder
        self.save_initial_state()
        return True
    