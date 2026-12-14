import sys
from memory import Memory, is_hex
from cpu import CPU

#Prevents unsupported characters (emojis, malformed bytes, etc.) in the terminal from causing a crash
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")


# Reads and validates command-line arguments (file, --trace, --start)
def parse_arguments(args):
    if len(args) < 2:
        print("Usage: python vole.py <program.txt> [--trace] [--start XY]")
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
            if len(addr_str) != 2 or not is_hex(addr_str):
                print(f"Error: Invalid start address '{addr_str}'.")
                sys.exit(1)

            start_addr = int(addr_str, 16)
            i += 2
        else:
            print(f"Error: Unknown option '{args[i]}'.")
            sys.exit(1)

    return filename, trace_mode, start_addr


# Prints loading errors in the format shown as LOAD ERRORS in the video
def print_load_errors(errors):
    print("LOAD ERRORS:")
    if len(errors) == 1 and errors[0][0] == 0:
        print(f"  {errors[0][2]}")
        return

    for line_num, reason, text in errors:
        if reason in ("missing ':'", "multiple ':'"):
            print(f"  Line {line_num}: {reason} in '{text}'")
        else:
            print(f"  Line {line_num}: {reason} '{text}'")

    print(f"{len(errors)} error(s) found. Program not run.")


# When the program finishes, it prints the final state according to the FINAL STATE format shown in the video
def print_final_state(cpu, memory):
    print("FINAL STATE:")
    if "at PC=" in cpu.stop_reason:
        print(f"  {cpu.stop_reason} after {cpu.steps} steps")
    else:
        print(f"  {cpu.stop_reason} at PC={cpu.stop_pc:02X} after {cpu.steps} steps")

    # Prints the 16 registers (R0–RF) in two rows
    first_row = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8))
    second_row = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8, 16))
    print("  " + first_row)
    print("  " + second_row)

    # Prints the changed memory cells on a single line in the format [80]=0C
    modified = memory.get_modified_cells()
    if not modified:
        print("  Changed memory: none")
    else:
        changed_str = " ".join(f"[{addr:02X}]={val:02X}" for addr, val in modified)
        print(f"  Changed memory: {changed_str}")


# Main execution flow
def main():
    filename, trace_mode, start_addr = parse_arguments(sys.argv)

    memory = Memory()
    success, errors = memory.load_from_file(filename)
    if not success:
        print_load_errors(errors)
        sys.exit(1)

    cpu = CPU(memory)
    cpu.run(start=start_addr, trace=trace_mode)

    # 1. OUTPUT section (each line indented with two spaces)
    print("OUTPUT:")
    for line in cpu.outputs:
        print(f"  {line}")

    # 2. TRACE section (only if --trace is provided)
    if trace_mode:
        print("TRACE:")
        print("  STEP PC IR    INSTRUCTION            EFFECT")
        for line in cpu.trace_lines:
            print(line)

    # 3. FINAL STATE section
    print_final_state(cpu, memory)


if __name__ == "__main__":
    main()