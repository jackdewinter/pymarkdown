#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "no title" 1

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
	echo "  Create a webserver hosting for the documentation from the project's 'newdocs' directory."
	echo ""
	echo "Flags:"
	echo "  -v,--verbose            Display detailed information during execution."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	VERBOSE_ARGS=
	DEBUG_MODE=0
	while (("$#")); do
		case "${1}" in
		-v | --verbose)
			VERBOSE_ARGS=--verbose
			shift
			;;
		-x | --debug)
			DEBUG_MODE=1
			shift
			;;
		-h | --help)
			show_usage
			;;
		-*) # unsupported flags
			echo "Error: Unsupported flag ${1}" >&2
			show_usage
			;;
		*) # unsupported positional arguments
			error_echo "Error: Unsupported positional argument '${1}'."
			show_usage 1
			;;
		esac
	done
}

# Parse any command line values.
parse_command_line "$@"
start_process 0

# Main body of the script.
${LOCAL_PIPENV_PATH} run mkdocs serve --livereload --config-file "${SCRIPT_DIR}/newdocs/mkdocs.yml" ${VERBOSE_ARGS}

complete_process 0
