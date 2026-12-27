#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Execute bulk performance scripts" 1

# Set up any project based local script variables.
PATH_TO_INIT_FILE=
MARKER_FILE=perf/deployed_performance_tests.txt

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
	echo "  Executes the tests for the project."
	echo ""
	echo "Flags:"
	echo "  --                      Used to separate this script's arguments from the application's arguments."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	VERBOSE_MODE=1
	DEBUG_MODE=0
	CAPTURE_MODE=0
	PARAMS=()
	while (("$#")); do
		if [[ ${CAPTURE_MODE} -eq 0 ]]; then
			case "$1" in
			-q | --quiet)
				VERBOSE_MODE=0
				shift
				;;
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
				show_usage 1 "Error: Unsupported flag '${1}'."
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

ensure_perform_deployed() {

	local error_string=""

	if [[ ! -f ${MARKER_FILE} ]]; then
		error_string="PyMarkdown repository has no record of a deployed performance directory."
	fi

	if [[ -z ${error_string} ]]; then
		marker_file_contents=$(cat ${MARKER_FILE})
		if [[ ! -d ${marker_file_contents} ]]; then
			error_string="PyMarkdown deployed performance directory '${marker_file_contents}' does not exist."
		fi

		if [[ "${marker_file_contents}" == */ ]]; then
			marker_file_contents="${marker_file_contents%/}"
		fi
	fi

	if [[ -z ${error_string} ]]; then
		PATH_TO_INIT_FILE="${marker_file_contents}"/init.sh
		if [[ ! -f ${PATH_TO_INIT_FILE} ]]; then
			error_string="PyMarkdown deployed performance directory '${marker_file_contents}' does not contain performance test scripts."
		fi
	fi

	if [[ -n ${error_string} ]]; then
		complete_process 1 "${error_string} Please run './perform_deplay.sh' first."
	fi
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process

ensure_perform_deployed

if [[ ${VERBOSE_MODE} -eq 0 ]]; then
	if ! is_in_array "-q" "${PARAMS[@]}"; then
		PARAMS+=("-q")
	fi
fi
if [[ ${DEBUG_MODE} -ne 0 ]]; then
	if ! is_in_array "-x" "${PARAMS[@]}"; then
		PARAMS+=("-x")
	fi
fi

${PATH_TO_INIT_FILE} "${PARAMS[@]}"

# Normal exit from the script.
complete_process 0
