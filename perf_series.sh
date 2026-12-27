#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Batch profiling of application" 1

# Set up any project based local script variables.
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
	echo "  -s,--start              Repeat count to start at."
	echo "  -e,--end                Repeat count to end at."
	echo "  -l,--list               List of comma separated repeat counts to use instead of -s and -e."
	echo "  -c,--count              Count of times for each series of repeats."
	echo "  -o,--only-first         Only clear the Python cache at the start of the series."
	echo "  -t,--tag                Tag to associate with this series of tests."
	echo "  -nr,--no-rules          Take measurements without processing any rules {Parser only.}"
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -h,--help               Display this help text."
	echo ""
	echo "Example:"
	echo "  Note: Repeats are the number of times the original test document is repeated"
	echo "        into a final document that is scanned."
	echo ""
	echo "  To run a series of tests, from 10 to 15 repeats:"
	echo "    $(basename "${SCRIPT_NAME}") -s 10 -e 15"
	echo "  To run a series of tests, from 10 to 15 repeats, twice:"
	echo "    $(basename "${SCRIPT_NAME}") -s 10 -e 15 --count 2"
	echo "  To run a series of tests, only 10 and 15 repeats, twice:"
	echo "    $(basename "${SCRIPT_NAME}") -l 10_15 --count 2"
	echo "  ./perf_series.sh -nr -l 1,5,10,20,50,100 -x -c 5"
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	NO_RULES_MODE=0
	DEBUG_MODE=0
	ONLY_FIRST=0
	VERBOSE_MODE=1
	TEST_SERIES_TAG=
	NUM_COUNT=1
	NUM_MINIMUM=1
	NUM_MAXIMUM=2
	ALTERNATE_REPEAT_LIST=
	while (("$#")); do
		case "${1}" in
		-s | --start)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the number of repeats to start at."
			fi
			NUM_MINIMUM=$2
			if ! [[ ${NUM_MINIMUM} =~ ^[1-9][0-9]*$ ]]; then
				show_usage 1 "Error: Argument ${1} is not followed by a valid integer: ${NUM_MINIMUM}"
			fi
			shift
			shift
			;;
		-e | --end)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the number of repeats to start at."
			fi
			NUM_MAXIMUM=${2}
			if ! [[ ${NUM_MAXIMUM} =~ ^[1-9][0-9]*$ ]]; then
				show_usage 1 "Error: Argument ${1} is not followed by a valid integer: ${NUM_MAXIMUM}"
			fi
			shift
			shift
			;;
		-c | --count)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the number of series to execute."
			fi
			NUM_COUNT=$2
			if ! [[ ${NUM_COUNT} =~ ^[1-9][0-9]*$ ]]; then
				show_usage 1 "Error: Argument ${1} is not followed by a valid integer: ${NUM_COUNT}"
			fi
			shift
			shift
			;;
		-l | --list)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by a list of repeat counts."
			fi
			ALTERNATE_REPEAT_LIST=${2}
			shift
			shift
			;;
		-t | --tag)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the tag to use."
			fi
			TEST_SERIES_TAG=${2}
			shift
			shift
			;;
		-o | --only-first)
			ONLY_FIRST=1
			shift
			;;
		-nr | --no-rules)
			NO_RULES_MODE=1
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

invoke_perf_sample_script() {

	echo "  Repeat Count: ${REPEAT_COUNT}"
	if ! "${SCRIPT_DIR}/perf_sample.sh" "${PERF_SAMPLE_ARGS[@]}" --repeats "${REPEAT_COUNT}" -c "${DEST_CSV_FILE}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Executing profile run for ${REPEAT_COUNT} repeats failed."
	fi
}

generate_statistics() {

	echo "Generating performance statistics for last sample with ${REPEAT_COUNT} repeats."
	if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} -c "import pstats; p = pstats.Stats('p0.prof'); p.sort_stats('tottime'), p.print_stats(20);" >"${TEMP_FILE}"; then
		cat_temp_file_and_complete_process 1 "Generating raw performance statistics failed."
	fi
	if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} utils/summarize_profile.py "${TEMP_FILE}" >"${DEST_STATS_FILE}"; then
		cat_temp_file_and_complete_process 1 "Generating curated performance statistics failed."
	fi

	echo ""
	echo "CSV file '${DEST_CSV_FILE}' written with sample timings."
	echo "RAW performance file located at '${RAW_PROFILE_FILE}'."
	echo "JSON file '${DEST_STATS_FILE}' written with sample timings."
}

perform_tests() {

	# If a comma separated repeat list, cycle through it...
	if [[ -n ${ALTERNATE_REPEAT_LIST} ]]; then

		IFS=',' read -r -a repeat_array <<<"${ALTERNATE_REPEAT_LIST}"
		for REPEAT_COUNT in "${repeat_array[@]}"; do
			invoke_perf_sample_script
		done

	# ... otherwise, do a simple loop.
	else
		REPEAT_COUNT=${NUM_MINIMUM}
		while [[ "${REPEAT_COUNT}" -le "${NUM_MAXIMUM}" ]]; do
			invoke_perf_sample_script
			((REPEAT_COUNT++))
		done
	fi
}

setup_perf_sample_arguments() {

	# Set up so we can pass the '--no-rules' argument to the perf_sample.sh script.
	PERF_SAMPLE_ARGS=()
	if [[ ${NO_RULES_MODE} -ne 0 ]]; then
		PERF_SAMPLE_ARGS=("--no-rules")
	fi

	# If asked to only clear the python cache for the first sample, do so before
	# any samples are taken, and make sure any following calls do not clear the cache.
	if [[ ${ONLY_FIRST} -ne 0 ]]; then
		if ! "${SCRIPT_DIR}/perf_sample.sh" --repeats 1 >"${TEMP_FILE}" 2>&1; then
			cat_temp_file_and_complete_process 1 "Executing warmup run before series failed."
		fi
		PERF_SAMPLE_ARGS+=("--no-clear-cache")
	fi
}

setup_output_files_and_locations() {

	# Determine where the output files will be written to and make sure that the directory exists.
	if [[ -n ${TEST_SERIES_TAG} ]]; then
		DEST_CSV_FILE="build/series-${TEST_SERIES_TAG}.csv"
		DEST_STATS_FILE="build/series-${TEST_SERIES_TAG}.json"
	else
		DEST_CSV_FILE=build/series.csv
		DEST_STATS_FILE="build/series.json"
	fi

	if ! mkdir -p "$(dirname "${DEST_CSV_FILE}")" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Creating test report directory failed.}"
	fi
	if [[ -f "${DEST_CSV_FILE}" ]]; then
		if ! rm "${DEST_CSV_FILE}" >/dev/null 2>&1; then
			cat_temp_file_and_complete_process 1 "{Removing target CSC file '${DEST_CSV_FILE}' failed.}"
		fi
	fi
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# Main body of the script.

setup_output_files_and_locations

setup_perf_sample_arguments

# Repeat the samples NUM_COUNT times.
for i in $(seq "${NUM_COUNT}"); do
	echo "Times Through Series: ${i}"
	perform_tests
done

generate_statistics

# Normal exit from the script.
complete_process 0
