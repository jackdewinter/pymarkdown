#!/usr/bin/env bash

# Set the script mode to "strict".
# http://redsymbol.net/articles/unofficial-bash-strict-mode/ without the fail fast.
set -uo pipefail

# Set up any project based local script variables.
SCRIPT_NAME=$(basename -- "${BASH_SOURCE[0]}")
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
TEMP_FILE=$(mktemp /tmp/"${SCRIPT_NAME}".XXXXXXXXX)

PATH_TO_INIT_FILE=
MARKER_FILE=perf/deployed_performance_tests.txt

SCRIPT_TITLE="Execute bu lk performance scripts"

# Perform any cleanup required by the script.
# shellcheck disable=SC2329
cleanup_function() {

	if [[ ${VERBOSE_MODE} -ne 0 ]]; then
		echo "{Performing clean up for script '${SCRIPT_NAME}'.}"
	fi

	# If the temp file was used, get rid of it.
	if [ -f "${TEMP_FILE}" ]; then
		rm "${TEMP_FILE}"
	fi

	# Restore the current directory.
	popd >/dev/null 2>&1 || exit
}

verbose_echo() {
	local echo_text=${1:-}

	if [ "${VERBOSE_MODE}" -ne 0 ]; then
		echo "${echo_text}"
	fi
}

# Start the main part of the script off with a title.
start_process() {

	verbose_echo "${SCRIPT_TITLE}..."
	verbose_echo ""
	verbose_echo "{Saving current directory prior to execution.}"
	if ! pushd "${SCRIPT_DIR}" >"${TEMP_FILE}" 2>&1; then
		cat "${TEMP_FILE}"
		complete_process 1 "Script cannot save the current directory before proceeding."
	fi

	trap cleanup_function EXIT
}

# Simple function to stop the process with information about why it stopped.
complete_process() {
	local SCRIPT_RETURN_CODE=${1}
	local COMPLETE_REASON=${2:-}

	if [ -n "${COMPLETE_REASON}" ]; then
		echo "${COMPLETE_REASON}"
	fi

	if [ "${SCRIPT_RETURN_CODE}" -ne 0 ]; then
		echo ""
		echo "${SCRIPT_TITLE} failed."
	else
		verbose_echo ""
		verbose_echo "${SCRIPT_TITLE} succeeded."
	fi

	exit "${SCRIPT_RETURN_CODE}"
}

# Give the user hints on how the script can be used.
show_usage() {
	local SCRIPT_NAME=$0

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
	exit 1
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
				show_usage
				;;
			--)
				CAPTURE_MODE=1
				shift
				;;
			-*) # unsupported flags
				echo "Error: Unsupported flag ${1}" >&2
				show_usage
				;;
			*) # preserve positional arguments
				echo "Error: Unsupported parameter ${1}" >&2
				show_usage
				;;
			esac
		else
			PARAMS+=("${1}")
			shift
		fi
	done

	if [[ ${DEBUG_MODE} -ne 0 ]]; then
		set -x
	fi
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
		echo "${error_string} Please run './perform_deplay.sh' first."
		exit 1
	fi
}

is_in_array() {
	local item_to_search_for="$1"
	local array_to_check_in=("${@:2}")

	for item in "${array_to_check_in[@]}"; do
		if [[ "${item}" == "${item_to_search_for}" ]]; then
			return 0 # Found
		fi
	done
	return 1 # Not found
}

# Parse any command line values.
parse_command_line "$@"

# Clean entrance into the script.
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
