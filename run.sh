#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "no title" 1

# Set up any project based local script variables.

# Give the user hints on how the script can be used.
show_usage() {
	local return_code_to_use=${1:-1}
	local message_to_write_to_stderr=${2:-}

	if [[ -n "${message_to_write_to_stderr}" ]]; then
		error_echo "${message_to_write_to_stderr}"
	fi

	echo ""
	echo "Usage:"
	echo "  $(basename "${SCRIPT_NAME}") [flags]"
	echo ""
	echo "Summary:"
	echo "  Launch the project's application."
	echo ""
	echo "Flags:"
	echo "  --                      Used to separate this script's arguments from the application's arguments."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	DEBUG_MODE=0
	PARAMS=()
	CAPTURE_MODE=0
	while (("$#")); do
		if [[ ${CAPTURE_MODE} -eq 0 ]]; then
			case "${1}" in
			-x | --debug)
				DEBUG_MODE=1
				shift
				;;
			-h | --help)
				show_usage 0
				;;
			--)
				CAPTURE_MODE=1
				shift
				;;
			-*) # unsupported flags
				show_usage 1 "Error: Unsupported flag ${1}"
				;;
			*) # unsupported positional arguments
				show_usage 1 "Error: Unsupported positional argument '${1}'."
				;;
			esac
		else
			PARAMS+=("${1}")
			shift
		fi
	done
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# If we are doing a performance run, make sure to use optimized python.
PYTHON_PERFORMANCE_ARGUMENTS=
if [[ ${PYMARKDOWNLINT__PERFRUN:-0} -ne 0 ]]; then
	PYTHON_PERFORMANCE_ARGUMENTS=-OO
fi

${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} ${PYTHON_PERFORMANCE_ARGUMENTS} "${SCRIPT_DIR}/main.py" "${PARAMS[@]}"
EXIT_CODE=$?
complete_process ${EXIT_CODE}
