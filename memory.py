import string


# Hem memory.py hem vole.py tarafindan ortak kullanilan hex kontrol fonksiyonu
def is_hex(s):
    return len(s) > 0 and all(c in string.hexdigits for c in s)


class Memory:
    def __init__(self):
        self.memory = [0] * 256
        self.start_memory = [0] * 256

    def read(self, address):
        return self.memory[address & 0xFF]

    def write(self, address, value):
        self.memory[address & 0xFF] = value & 0xFF

    def save_initial_state(self):
        self.start_memory = self.memory.copy()

    def get_modified_cells(self):
        return [(i, self.memory[i]) for i in range(256) if self.memory[i] != self.start_memory[i]]

    def load_from_file(self, filename):
        error_list = []
        valid_entries = []

        try:
            # ANSI veya farkli kodlamali dosyalardaki yorum satirlarinin cokmemesi icin errors="replace"
            with open(filename, "r", encoding="utf-8-sig", errors="replace") as file:
                for line_num, raw_line in enumerate(file, start=1):
                    clean_line = raw_line.split(";")[0].strip()
                    if not clean_line:
                        continue

                    if ":" not in clean_line:
                        error_list.append((line_num, "missing ':'", clean_line))
                        continue

                    parts = clean_line.split(":")
                    if len(parts) > 2:
                        error_list.append((line_num, "multiple ':'", clean_line))
                        continue

                    addr_str = parts[0].strip()
                    val_str = parts[1].strip()

                    if not is_hex(addr_str):
                        error_list.append((line_num, "invalid hex address", clean_line))
                        continue

                    if not is_hex(val_str):
                        error_list.append((line_num, "invalid hex value", clean_line))
                        continue

                    addr = int(addr_str, 16)
                    if len(addr_str) != 2:
                        error_list.append((line_num, "address must be 2 hex digits", clean_line))
                    elif len(val_str) not in (2, 4):
                        error_list.append((line_num, "value must be 2 or 4 hex digits", clean_line))
                    elif addr == 0xFF and len(val_str) == 4:
                        error_list.append((line_num, "instruction overflows FF boundary", clean_line))
                    else:
                        valid_entries.append((addr, val_str))

        except OSError:
            return False, [(0, "file error", f"Could not open or read file '{filename}'")]

        if error_list:
            return False, error_list

        for addr, val_str in valid_entries:
            self.write(addr, int(val_str[:2], 16))
            if len(val_str) == 4:
                self.write(addr + 1, int(val_str[2:], 16))

        self.save_initial_state()
        return True, []