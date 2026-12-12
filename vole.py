import sys
import string
from memory import Memory
from cpu import CPU


# Komut satiri argumanlarini (dosya, --trace, --start) okur ve kontrol eder
def parse_arguments(args):
    if len(args) < 2:
        print("Usage: py vole.py <program.txt> [--trace] [--start XY]")
        sys.exit(1)

    filename = args[1]
    trace_mode = False
    start_addr = 0x00

    i = 2
    while i < len(args):
        if args[i] == "--trace":
            trace_mode = True
            i += 1
        elif args[i] == "--start":
            if i + 1 >= len(args):
                print("Error: --start requires a 2-digit hex address.")
                sys.exit(1)

            addr_str = args[i + 1]
            if len(addr_str) != 2 or not all(c in string.hexdigits for c in addr_str):
                print(f"Error: Invalid start address '{addr_str}'.")
                sys.exit(1)

            start_addr = int(addr_str, 16)
            i += 2
        else:
            print(f"Error: Unknown option '{args[i]}'.")
            sys.exit(1)

    return filename, trace_mode, start_addr


# Program bittiginde durma nedenini, yazmaclari ve degisen bellegi yazdirir
def print_final_state(cpu, memory):
    print("FINAL STATE:")
    if "at PC=" in cpu.stop_reason:
        print(cpu.stop_reason)
    else:
        print(f"{cpu.stop_reason} at PC={cpu.stop_pc:02X}")

    # 16 yazmaci (R0-RF) iki satir halinde ekrana basar
    print("Registers:")
    first_row = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8))
    second_row = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8, 16))
    print("  " + first_row)
    print("  " + second_row)

    # Baslangica gore degeri degisen bellek hucrelerini listeler
    print("Modified Memory:")
    modified = memory.get_modified_cells()
    if not modified:
        print("  (none)")
    else:
        for addr, val in modified:
            print(f"  [{addr:02X}] = {val:02X}")


# Ana calistirma akisi
def main():
    filename, trace_mode, start_addr = parse_arguments(sys.argv)

    # Bellegi olustur ve program dosyasini yukle
    memory = Memory()
    if not memory.load_from_file(filename):
        sys.exit(1)

    # Islemciyi baslat ve secilen adresten calistir
    cpu = CPU(memory)
    cpu.run(start=start_addr, trace=trace_mode)

    # 1. OUTPUT bolumu
    print("OUTPUT:")
    for line in cpu.outputs:
        print(line)

    # 2. TRACE bolumu (sadece --trace verildiyse)
    if trace_mode:
        print("TRACE:")
        for line in cpu.trace_lines:
            print(line)

    # 3. FINAL STATE bolumu
    print_final_state(cpu, memory)


if __name__ == "__main__":
    main()