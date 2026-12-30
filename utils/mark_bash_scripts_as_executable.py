"""
Module to scan the current git repository for any scripts that are not marked
as executable in Git, and mark them as such.
"""

import stat
import subprocess
import sys
from typing import List


def __execute_successful_git_command(
    command_args: List[str], failure_title: str
) -> str:
    git_command = subprocess.run(
        command_args,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if git_command.returncode:
        if not failure_title.endswith(" "):
            failure_title += " "
        print(
            f"Git command {failure_title}failed with return code {git_command.returncode}.",
            file=sys.stderr,
        )
        if err_strip := git_command.stderr.strip():
            print(f"Error content:\n{err_strip}", file=sys.stderr)
        sys.exit(1)
    return git_command.stdout


def __get_process_base_directory() -> str:

    print("Retrieving project base directory.")
    stdout = __execute_successful_git_command(
        ["git", "rev-parse", "--show-toplevel"], "to get project directory"
    )
    return stdout.splitlines()[0]


def __get_bash_scripts_registrered_with_git_project(
    project_base_directory_path: str,
) -> List[str]:

    print("Retrieving bash script files (*.sh) under project base directory.")
    stdout = __execute_successful_git_command(
        [
            "git",
            "-C",
            project_base_directory_path,
            "ls-files",
            "-s",
            "**/*.sh",
            "-s",
            "*.sh",
        ],
        "to get git registered files",
    )
    return stdout.splitlines()


def __get_scripts_to_mark_as_executable(eligible_scripts: List[str]):

    print()
    print("Eligible bash script files (*.sh).")
    print()
    print("File Mode           Path")
    print("------------------  --------------------")

    paths_to_mark_as_executable: List[str] = []
    for next_script_info in eligible_scripts:
        if not next_script_info.startswith("100"):
            continue

        git_ls_split_info = next_script_info.split()
        mode = int(git_ls_split_info[0], 8)  # convert octal string to int
        file_mode = stat.filemode(mode)
        print(f"{git_ls_split_info[0]}({file_mode})  {git_ls_split_info[3]}")
        if file_mode.count("x") != 3:
            paths_to_mark_as_executable.append(git_ls_split_info[3])

    print()
    print(f"Count of eligible scripts:              {len(eligible_scripts)}")
    print(f"Count of scripts to mark as executable: {len(paths_to_mark_as_executable)}")
    return paths_to_mark_as_executable


def __mark_files(paths_to_mark_as_executable: List[str]):

    # git update-index --chmod=+x "{}"
    for i in paths_to_mark_as_executable:

        print(f"Marking file {i} as executable with Git.")
        __execute_successful_git_command(
            ["git", "update-index", "--chmod=+x", i], "to mark file {i} as executable"
        )


def __main():

    project_base_directory_path = __get_process_base_directory()
    eligible_scripts = __get_bash_scripts_registrered_with_git_project(
        project_base_directory_path
    )
    if not eligible_scripts:
        print("No eligible bash scripts were found.")
        sys.exit(0)

    paths_to_mark_as_executable = __get_scripts_to_mark_as_executable(eligible_scripts)
    if paths_to_mark_as_executable:
        print()
        __mark_files(paths_to_mark_as_executable)
        sys.exit(1)
    print("No scripts to mark as executable.")


__main()
