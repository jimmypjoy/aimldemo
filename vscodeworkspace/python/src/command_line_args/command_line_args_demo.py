"""
Command line arguments demo.

Python stores command line arguments in the list `sys.argv`:
  - sys.argv[0] is always the name of the script itself
  - sys.argv[1:] are the arguments passed by the user
  - every argument is a string (convert with int(), float() etc. if needed)

Run it like this:
    python command_line_args_demo.py hello 42 "two words"
"""

import sys


def main():
    # Total number of arguments, including the script name
    print(f"Total number of args (including script name): {len(sys.argv)}")

    # Number of arguments passed by the user (excluding the script name)
    print(f"Number of user args passed: {len(sys.argv) - 1}")

    print(f"Script name (sys.argv[0]): {sys.argv[0]}")

    if len(sys.argv) == 1:
        print("No arguments passed. Try: python command_line_args_demo.py hello 42")
        return

    # Print each argument with its index
    print("Arguments passed:")
    for index, arg in enumerate(sys.argv[1:], start=1):
        print(f"  sys.argv[{index}] = {arg}  (type: {type(arg).__name__})")


if __name__ == "__main__":
    main()
