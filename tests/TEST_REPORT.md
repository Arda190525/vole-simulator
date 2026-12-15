# Test Report
## 1. How to run tests
It is run with the python tests/run_tests.py command. The runner finds and executes the program files in the tests/ folder. It runs each one with the simulator (vole.py). The output is compared against the _expected.txt file. It prints PASS, FAIL, or CRASH, and shows differing lines on FAIL. At the very end, it reports how many tests passed. The file naming convention is as follows: 
name.txt is the program file, and name_expected.txt is the expected output. Tests ending with _trace are run with the --trace flag.

## 2. Team tests

All expected outputs were calculated manually without running the simulator.

|Test |Author |What It Tests | Result |
|---|---|---|---|
| float_add | Arda Temur (C) | floating-point addition  | PASS |
| float_overflow | Arda Temur (C) | FLOAT OVERFLOW halt | PASS |
| loop_jump | Yusuf Yiğit Beşli (B) | Counter loop with conditional and unconditional JUMP (B) | PASS |
| signed_add | Yusuf Yiğit Beşli (B) | Two's complement ADD overflow (7F + 01) | PASS |
| memory_ops | Muhammed Berat Yılmaz (A) | Direct and indirect memory access, output modes, self-modifying code | PASS |
| load_errors | Muhammed Berat Yılmaz (A) | Loader error detection (4 error types)  | PASS |

### float_add
- **This test verifies:** Instruction 6 (floating-point addition) and F's float printing mode (X=3)
- **Edge cases:** Three cases of my choice:
  - 7A + 08: adding the smallest number to a large one so it is completely truncated
  - 5C + DA: different signs, requiring left-normalization of the result
  - 6C + EC: result evaluates to exact zero

### float_overflow
- **This test verifies:** The simulator halts with FLOAT OVERFLOW when a sum exceeds the format range.
- **Edge cases:**
  - Pre-overflow output preserved, subsequent instructions not executed, destination register unchanged, and halt PC set to the    faulting instruction's address

### loop_jump
- **This test verifies:** A counter loop using the JUMP instruction (B)
- **Edge cases:**
  - Conditional jump (B1xx): leaves the loop when R1 equals R0
  - Unconditional jump (B0xx): always jumps back to the start of the loop

### signed_add
- **This test verifies:** Two's complement addition (5) and signed decimal output (F, X=1)
- **Edge cases:**
  - 7F + 01 overflows: the result keeps only the low 8 bits (80)
  - 80 is printed as -128 in signed decimal

### memory_ops
- **This test verifies:** Direct and indirect memory access (1, 2, 3, D, E) and output modes (F)
- **Edge cases:**
  - A negative value (FB = -5) is stored, loaded back and printed as signed decimal
  - Indirect addressing with D and E: the address is held in a register
  - ASCII output (F, X=2)
  - Self-modifying code: a STORE turns the instruction at 1A into HALT before it runs

### load_errors
- **This test verifies:** The loader detects invalid lines and does not run the program
- **Edge cases:**
  - Multiple ':' in one line
  - Non-hex address (0G)
  - 3-digit value
  - 4-digit instruction at FF (crosses the end of memory)
  - A comment line is skipped and not counted as an error

## 3. Verification of the Examples from the Video

Why the three examples from the video were added: The assignment requires the output for these three programs to match the video. The runner checks this automatically.
Expected outputs were not calculated manually, but taken directly from the video. These are separate from the team's 6 tests.

| Test | References | That it verifies | Result |
|---|---|---|---|
| sample1_trace | Video, 1. example (--trace) | trace line format, OUTPUT, FINAL STATE, and modified memory | PASS |
| sample2_output | Video, 2. example | `F`'s 4 output modes (hex, signed, ASCII, float), FP addition | PASS |
| sample3_errors | Video, 3. example | LOAD ERRORS format, and not executing the program when the file is invalid | PASS |

**Total: 9 / 9 tests passed.**

## 4. Bugs Found by the Tests
- float_overflow: The simulator initially crashed because Float8Error was unhandled in the CPU until Yusuf added error handling to instruction 6 so it halts with FLOAT OVERFLOW.

- sample2_output: Instruction F (mode X=2) printed ASCII characters inside quotes ('H') instead of unquoted as required by the video, which was subsequently fixed.

- sample1_trace: Line-by-line comparison revealed mismatches against the video in trace column alignment, instruction text, and the EFFECT column, which Yusuf corrected.

- Runner: The runner initially misclassified intentional sys.exit(1) terminations on invalid files as crashes until crash detection was updated to check exclusively for a Python traceback.

## 5. Limitations
- --start option: The runner always starts programs at address 00; starting with --start XY is not tested.
- Step limit: There is no test program verifying that execution halts with STEP LIMIT REACHED at 1000 steps.

