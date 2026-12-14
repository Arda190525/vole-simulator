#It runs the programs in the tests folder and compares them against the expected output.
#It is executed as follows: python tests/run_tests.py
import os
import subprocess
import sys
tests_lists = os.listdir("tests")
total=0
passed=0
for name in tests_lists: 
    #It allows us to find the program files separately in the expected format and in .txt format.
    if name.endswith(".txt") and not name.endswith("_expected.txt"):
        print(name)
        total=total+1
        path = os.path.join("tests", name)
        command = [sys.executable, "vole.py", path]
        if "_trace" in name:
            command.append("--trace")
        result = subprocess.run(command, capture_output=True, text=True) #Runs the simulator and captures its output
        expected_name = name.replace(".txt", "_expected.txt")
        expected_path = os.path.join("tests", expected_name)
        with open(expected_path, "r", encoding="utf-8") as f: #The expected file is read.
            expected = f.read()
        if "Traceback" in result.stderr: #Only a Python Traceback counts as a crash.
            print("CRASH")
            print(result.stderr)
        else:
            if result.stdout.strip() == expected.strip(): #A decision is made based on the comparison.
                print("PASS")
                passed = passed+1
            else:
                print("FAIL")
                got_lines = result.stdout.strip().splitlines()
                expected_lines = expected.strip().splitlines()
                for i in range(max(len(got_lines), len(expected_lines))):
                    if i < len(got_lines):
                        got = got_lines[i]
                    else:
                        got = ""
                    if i < len(expected_lines):
                       exp = expected_lines[i]
                    else:
                        exp = ""
                    if got != exp: #The differences are displayed.
                        print(f"Line {i+1}: expected '{exp}' but got '{got}'")
                
print(f"{passed} / {total} tests passed") #Prints the summary
            