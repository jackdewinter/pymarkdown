"""
Module to fetch a performance sample against a single file.
"""

import argparse
import os
import subprocess
import sys
import time


def __validate_bash_path(input_string: str) -> str:
    if not os.path.isfile(input_string):
        raise argparse.ArgumentTypeError(f"Bash path '{input_string}' must exist.")
    return input_string


def __handle_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(  # type: ignore
        description="Analyze PyTest tests to determine if extra coverage is present."
    )
    parser.add_argument(
        "-b",
        "--bash-path",
        type=__validate_bash_path,
        dest="bash_path",
        action="store",
        required=False,
        default="bash",
        help="Path to the bash executable to use for running the tests. (Default='bash')",
    )
    # parser.add_argument(
    #     "-r",
    #     "--remove-package-if",
    #     dest="remove_items",
    #     type=__remove_item_type,
    #     action="append",
    #     help="packages to remove in 'version:package_name' format",
    # )
    parser.add_argument(
        "-nr",
        "--no-rules",
        action="store_true",
        dest="no_rules",
        help="scan without any rules",
    )
    return parser.parse_args()


args = __handle_arguments()

my_env = os.environ.copy()
my_env["PYMARKDOWNLINT__PERFRUN"] = "1"

command_line = [str(args.bash_path), "run.sh", "--"]
if args.no_rules:
    command_line.extend(["-d", "\\*"])
command_line.extend(["scan", "build/ptest/test.md"])
print(command_line)

start_time = time.time()
xx = subprocess.run(command_line, env=my_env, check=True)
value = time.time() - start_time

print(xx.returncode)
print("--")
print(xx.stdout)
print("--")
print(xx.stderr)
print("--")
if xx.returncode:
    sys.exit(1)
print(f"{value:.3f}")
