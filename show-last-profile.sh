#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "no title" 1

# Set up any project based local script variables.
PROFILE_PATH="${SCRIPT_DIR}/p0.prof"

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
	echo "  Shows the last performance-timing profile taken by one of the 'perf_*.sh' scripts."
	echo ""
	echo "Flags:"
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	DEBUG_MODE=0
	while (("$#")); do
		case "${1}" in
		-x | --debug)
			DEBUG_MODE=1
			shift
			;;
		-h | --help)
			show_usage 0
			;;
		-*) # unsupported flags
			show_usage 1 "Error: Unsupported flag '${1}'."
			;;
		*) # unsupported positional arguments
			show_usage 1 "Error: Unsupported positional argument '${1}'."
			;;
		esac
	done
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# Main body of the script.
if ! [[ -f ${PROFILE_PATH} ]]; then
	complete_process 1 "Profile file '${PROFILE_PATH}' does not exist. Run one of the 'perf_*.sh' scripts first."
fi

if ! ${LOCAL_PIPENV_PATH} run snakeviz "${PROFILE_PATH}"; then
	complete_process 1 "Unable to execute the snakeviz visualizer on profile '${PROFILE_PATH}'."
fi

complete_process 0
