#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Profiling application constructed sample file" 2

# Set up any project based local script variables.
TEST_FILE_DIRECTORY="${SCRIPT_DIR}/build/ptest"
PYTHONPYCACHEPREFIX="${SCRIPT_DIR}"/.pycache
SINGLE_TEST_SOURCE_FILE=test/resources/performance/sample.md

RAW_PROFILE_FILE="${SCRIPT_DIR}/p0.prof"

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
	echo "  Executes a scan of a constructed document, capturing timing measurements."
	echo ""
	echo "Flags:"
	echo "  -c,--csv-file {file}    Append results to file in CSV format."
	echo "  -r,--repeats {num}      Number of repititions of the test document to merge together. Default 10."
	echo "  -nr,--no-rules          Take measurements without processing any rules {Parser only.}"
	echo "  -nc,--no-clear-cache    Do not clear the Python cache. Only recommended for repeated calls of this script."
	echo "  -v,--view               View the measured performance metrics."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	NO_RULES_MODE=0
	NO_CLEAR_MODE=0
	DEBUG_MODE=0
	VIEW_MODE=0
	VERBOSE_MODE=1
	NUM_REPEATS=10
	CSV_OUTPUT=
	while (("$#")); do
		case "$1" in
		-c | --csv-file)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the file to write to."
			fi
			CSV_OUTPUT=${2}
			shift
			shift
			;;
		-r | --repeats)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the number of repititions to use."
			fi
			NUM_REPEATS=${2}
			if ! [[ ${NUM_REPEATS} =~ ^[1-9][0-9]*$ ]]; then
				show_usage 1 "Error: Argument ${1} is not followed by a valid number: ${NUM_REPEATS}"
			fi
			shift
			shift
			;;
		-v | --view)
			VIEW_MODE=1
			shift
			;;
		-nr | --no-rules)
			NO_RULES_MODE=1
			shift
			;;
		-nc | --no-clear-cache)
			NO_CLEAR_MODE=1
			shift
			;;
		-x | --debug)
			DEBUG_MODE=1
			shift
			;;
		-q | --quiet)
			VERBOSE_MODE=0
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

# If in view mode, use SnakeViz to visualize.
execute_view_mode_if_enabled() {

	if [[ ${VIEW_MODE} -ne 0 ]]; then
		verbose_echo ""
		verbose_echo "Starting SnakeViz to view performance profile..."
		${LOCAL_PIPENV_PATH} run snakeviz "${RAW_PROFILE_FILE}"
		complete_process 0
	fi
}

create_test_artifacts() {

	# Make sure we have a directory to create the test files for profiling in, and ensure
	# that it is empty before we start processing.
	if ! mkdir -p "${TEST_FILE_DIRECTORY}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Creating test report directory failed.}"
	fi
	if ! rm -r "${TEST_FILE_DIRECTORY:?}"/* >/dev/null 2>&1; then
		echo "no 1"
	fi

	SINGLE_TEST_DESTINATION_FILE="${TEST_FILE_DIRECTORY}"/test.md

	# Create a composite document with NUM_REPEATS copies of the source document.
	verbose_echo "{Creating single document with ${NUM_REPEATS} copies of '${SINGLE_TEST_SOURCE_FILE}'.}"
	for _ in $(seq "${NUM_REPEATS}"); do
		cat "${SINGLE_TEST_SOURCE_FILE}" >>"${SINGLE_TEST_DESTINATION_FILE}"
	done

	SINGLE_TEST_DESTINATION_FILE=$(realpath --relative-to="${SCRIPT_DIR}" "${SINGLE_TEST_DESTINATION_FILE}")

	# ls -la "${SINGLE_TEST_SOURCE_FILE}"
	# ls -la "${SINGLE_TEST_DESTINATION_FILE}"
}

reset_python_compilation_caches() {

	if ${LOCAL_PYTHON_PATH} -OO -c "import os,sys; sys.exit(os.path.isfile('${BASH_EXEC}'))" >"${TEMP_FILE}" 2>&1; then
		complete_process 1 "Specified bash path '${BASH_EXEC}' is not a valid path from a Python point of view."
	fi

	verbose_echo "{Removing existing Python caches...}"
	if [[ -d "${PYTHONPYCACHEPREFIX}" ]]; then
		if ! rm -r "${PYTHONPYCACHEPREFIX}" >/dev/null 2>&1; then
			cat_temp_file_and_complete_process 1 "{Removing of Python cache directory failed.}"
		fi
	fi
	if ! ${LOCAL_PYTHON_PATH} -Bc "import pathlib; [p.unlink() for p in pathlib.Path('.').rglob('*.py[co]')]" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Removing '.py' files failed.}"
	fi
	if ! ${LOCAL_PYTHON_PATH} -Bc "import pathlib; [p.rmdir() for p in pathlib.Path('.').rglob('__pycache__')]" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Removing '__pycache__' directory locations failed.}"
	fi

	# ... and then take the steps to properly create any needed caching by running through a single pass once.
	verbose_echo "{Running single source pass to warm up caches...}"
	if ! ${LOCAL_PYTHON_PATH} -m compileall pymarkdown >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Pre-compilation of project failed.}"
	fi
	if ! ${LOCAL_PYTHON_PATH} -OO -c "import subprocess; subprocess.run(['${BASH_EXEC}','run.sh','--','scan','${SINGLE_TEST_SOURCE_FILE}'])" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Pre-measurement pass of project failed.}"
	fi
}

execute_performance_sample() {

	verbose_echo "{Scanning created document...}"
	PARAMS=()

	if [[ ${NO_RULES_MODE} -ne 0 ]]; then
		PARAMS+=("--no-rules")
	fi
	if [[ "${BASH_EXEC}" != "bash" ]]; then
		PARAMS+=("--bash-path")
		PARAMS+=("${BASH_EXEC}")
	fi

	if ! ${LOCAL_PYTHON_PATH} -OO "${SCRIPT_DIR}/utils/perf_sample.py" "${PARAMS[@]}" >"${TEMP_FILE2}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Python sample script failed."
	fi
	verbose_echo "{Document scanning completed.}"
}

generate_stats_output() {

	EXECUTION_TIME=$(tail -n 1 "${TEMP_FILE2}")
	LINES_IN_PROF_OUTPUT=$(sed -n '$=' "${TEMP_FILE2}")

	if [[ -n ${CSV_OUTPUT} ]]; then
		echo "${NUM_REPEATS},${LINES_IN_PROF_OUTPUT},${EXECUTION_TIME}" >>"${CSV_OUTPUT}"
	else
		verbose_echo ""
		verbose_echo "Repeats in File: ${NUM_REPEATS}"
		verbose_echo "Lines in output: ${LINES_IN_PROF_OUTPUT}"
		verbose_echo "Execution time:  ${EXECUTION_TIME}"
		verbose_echo ""
	fi
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
load_properties_from_file
load_properties_from_file 1
verbose_echo ""
start_process 0

# Main body of the script.

execute_view_mode_if_enabled

get_bash_executable_path

create_test_artifacts

# Remove any __pycache__ related files unless asked not to.
if [[ ${NO_CLEAR_MODE} -eq 0 ]]; then
	reset_python_compilation_caches
else
	verbose_echo "Resetting Python caches skipped by request."
fi

execute_performance_sample

generate_stats_output

# Normal exit from the script.
complete_process 0
