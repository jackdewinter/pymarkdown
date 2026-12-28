#!/usr/bin/env bash

# Set the script mode to "strict".
# http://redsymbol.net/articles/unofficial-bash-strict-mode/ without the fail fast.
set -uo pipefail

# Set up any project based local script variables.
SCRIPT_NAME=$(basename -- "${BASH_SOURCE[0]}")
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
TEMP_FILE=$(mktemp /tmp/"${SCRIPT_NAME}".XXXXXXXXX)

SCRIPT_TITLE="Bulk performance testing"

INSTALLED_VERSION_FILE_NAME="installed_version.txt"
generated_test_markdown_file="test_markdown_file.md"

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
	echo "  xxx."
	echo ""
	echo "Flags:"
	echo "  -s,--source             Generator to use for creating the test file (default=simple)."
	echo "  -c,--count              Count of test cases for the generator to create (default=100)."
	echo "  -r,--repeat             Number of times to repeat the scan of the text file. (default=1)."
	echo "  -p,--pause              Pause time in seconds between repeated scans. (default=10)."
	echo "  -o,--output             File path to write the test statistics to. (default=stdout)."
	echo "  -f,--force              Force a clean version to be installed."
	echo "  -v,--version            Version of PyMarkdown to install for testing."
	echo "  -l,--local              Path to a local installation of PyMarkdown to install for testing."
	echo "  -u,--uninstall          Uninstall virtual environment and lock files and exit."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -h,--help               Display this help text."
	echo ""
	exit 1
}

# Parse the command line.
parse_command_line() {

	DEBUG_MODE=0
	FORCE_MODE=0
	UNINSTALL_MODE=0
	VERBOSE_MODE=1
	VERSION_TO_INSTALL=
	LOCAL_PATH=
	TEST_SOURCE="simple"
	TEST_COUNT=100
	REPEAT_COUNT=1
	PAUSE_COUNT=10
	OUTPUT_FILE=stdout
	PARAMS=()
	while (("$#")); do
		case "$1" in
		-f | --force)
			FORCE_MODE=1
			shift
			;;
		-u | --uninstall)
			UNINSTALL_MODE=1
			shift
			;;
		-v | --version)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the version to install." >&2
				show_usage
			fi
			VERSION_TO_INSTALL="${2}"
			shift
			shift
			;;
		-l | --local)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the version to install." >&2
				show_usage
			fi
			LOCAL_PATH="${2}"
			shift
			shift
			;;
		-s | --source)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the test generator to use." >&2
				show_usage
			fi
			TEST_SOURCE="${2}"
			shift
			shift
			;;
		-c | --count)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the number of cases for the generate to create." >&2
				show_usage
			fi
			TEST_COUNT="${2}"
			shift
			shift
			;;
		-r | --repeat)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the number of cases for the generate to create." >&2
				show_usage
			fi
			REPEAT_COUNT="${2}"
			shift
			shift
			;;
		-p | --pause)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the pause time (in seconds) between repeated tests." >&2
				show_usage
			fi
			PAUSE_COUNT="${2}"
			shift
			shift
			;;
		-o | --output)
			if [ -z "${2:-}" ]; then
				echo "Error: Argument ${1} must be followed by the file path to write the output to." >&2
				show_usage
			fi
			OUTPUT_FILE="${2}"
			shift
			shift
			;;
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
		-*) # unsupported flags
			echo "Error: Unsupported flag ${1}" >&2
			show_usage
			;;
		*) # preserve positional arguments
			PARAMS+=("${1}")
			shift
			;;
		esac
	done

	if [[ ${DEBUG_MODE} -ne 0 ]]; then
		set -x
	fi
}

pre_start_check_parmeters() {

	if [[ -z ${VERSION_TO_INSTALL} ]] && [[ -z ${LOCAL_PATH} ]] && [[ ${UNINSTALL_MODE} -ne 1 ]]; then
		echo "Either --version or --local must be used to specify a version to install for testing."
		exit 1
	fi

	if [[ -n ${VERSION_TO_INSTALL} ]] && [[ -n ${LOCAL_PATH} ]]; then
		echo "Both --version and --local cannot be used to specify a version to install for testing."
		exit 1
	fi

	if [[ -n ${VERSION_TO_INSTALL} ]]; then
		semver_regex='^[0-9]+\.[0-9]+\.[0-9]+$'
		if ! [[ ${VERSION_TO_INSTALL} =~ ${semver_regex} ]]; then
			echo "Specified version '${VERSION_TO_INSTALL}' is not a valid version like '1.2.3'."
			exit 1
		fi

		if ! pip index versions pymarkdownlnt | grep " ${VERSION_TO_INSTALL}," >/dev/null; then
			echo "Specified version '${VERSION_TO_INSTALL}' does not exist in package repository."
			exit 1
		fi
	fi

	if [[ -n ${LOCAL_PATH} ]]; then
		if [[ ! -d ${LOCAL_PATH} ]]; then
			echo "Specified local diretory '${LOCAL_PATH}' does not exist."
			exit 1
		fi
		if [[ "${LOCAL_PATH}" == */ ]]; then
			LOCAL_PATH="${LOCAL_PATH%/}"
		fi
		local prop_file="${LOCAL_PATH}/project.properties"
		if [[ ! -f ${prop_file} ]]; then
			echo "Specified local diretory '${LOCAL_PATH}' does not contain the expected 'project.properties' file."
			exit 1
		fi
		if ! cat ../pymarkdown/project.properties | grep "PYTHON_MODULE_NAME=pymarkdown" >/dev/null; then
			echo "The 'project.properties' file in the specified local diretory '${LOCAL_PATH}' does not specify a PyMarkdown module."
			exit 1
		fi
		if ! ls -la "${LOCAL_PATH}"/dist/*.whl >/dev/null; then
			echo "The specified local diretory '${LOCAL_PATH}' does not contain a '.whl' file in its 'dist' directory."
			exit 1
		fi
	fi

	if ! test_partial_path_var "${TEST_SOURCE}"; then
		exit 1
	fi
	data_source=${SCRIPT_DIR}/generators/${TEST_SOURCE}.py
	if ! [[ -f ${data_source} ]]; then
		echo "Python test document generator script '${data_source}' does not exist."
		exit 1
	fi

	if [[ ! -n "${TEST_COUNT}" || ! "${TEST_COUNT}" =~ ^[0-9]+$ || TEST_COUNT -lt 1 || TEST_COUNT -gt 10000 ]]; then
		echo "Count of test cases (${TEST_COUNT}) must be an integer between 1 and 10000."
		exit 1
	fi

	if [[ ! -n "${REPEAT_COUNT}" || ! "${REPEAT_COUNT}" =~ ^[0-9]+$ || REPEAT_COUNT -lt 1 || REPEAT_COUNT -gt 10000 ]]; then
		echo "Repeat of tests (${REPEAT_COUNT}) must be an integer between 1 and 10000."
		exit 1
	fi

	if [[ ! -n "${PAUSE_COUNT}" || ! "${PAUSE_COUNT}" =~ ^[0-9]+$ || PAUSE_COUNT -lt 0 || REPEAT_COUNT -gt 300 ]]; then
		echo "Pause between tests in seconds (${PAUSE_COUNT}) must be an integer between 0 and 300."
		exit 1
	fi
}

test_partial_path_var() {
	local value="$1"

	# Reject empty values
	if [[ -z "${value}" ]]; then
		echo "Error: Value cannot be empty" >&2
		return 1
	fi

	# Reject absolute paths (starting with /)
	if [[ "${value}" == /* ]]; then
		echo "Error: Absolute paths are not allowed" >&2
		return 1
	fi

	# Reject paths containing '..' (directory traversal)
	if [[ "${value}" == *".. "* || "${value}" == *".."* ]]; then
		echo "Error: '..' is not allowed in path segments" >&2
		return 1
	fi

	# Reject leading or trailing slashes
	if [[ "${value}" == */ || "${value}" == /* ]]; then
		echo "Error: Leading/trailing slashes are not allowed" >&2
		return 1
	fi
}

remove_old_installation() {

	if [[ -d .venv ]]; then
		verbose_echo "    Removing old virtual environment."
		if ! rm -rf .venv >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove old virtual environment."
		fi

		verbose_echo "    Setting up new virtual environment."
		if ! mkdir .venv >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove old virtual environment."
		fi
	fi

	if [[ -f Pipfile ]]; then
		verbose_echo "    Removing existing Pipfile."
		if ! rm Pipfile >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove existing Pipfile."
		fi
	fi
	if [[ -f Pipfile.lock ]]; then
		verbose_echo "    Removing existing Pipfile.lock."
		if ! rm Pipfile.lock >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove existing Pipfile.lock."
		fi
	fi
}

install_new_version() {

	export PIPENV_VENV_IN_PROJECT=1

	verbose_echo "    Creating virtual environment lock file."
	if ! pipenv lock >"${TEMP_FILE}" 2>&1; then
		cat "${TEMP_FILE}"
		complete_process 1 "Unable to lock to create new package installation."
	fi

	verbose_echo "    Syncing with virtual environment."
	if ! pipenv sync >"${TEMP_FILE}" 2>&1; then
		cat "${TEMP_FILE}"
		complete_process 1 "Unable to sync to create new package installation."
	fi

	if [[ -n "${LOCAL_PATH}" ]]; then
		verbose_echo "    Installing local PyMarkdown version."
		if ! pipenv install "${LOCAL_PATH}"/dist/*.whl --clear >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to install new version of package to test."
		fi

		verbose_echo "    Validating PyMarkdown version installation."
		if ! pipenv run pymarkdown version >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to install new version of package to test."
		fi
	else
		verbose_echo "    Installing PyMarkdown version ${VERSION_TO_INSTALL}."
		if ! pipenv install "pymarkdownlnt==${VERSION_TO_INSTALL}" >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to install new version of package to test."
		fi

		verbose_echo "    Validating PyMarkdown version installation."
		if ! pipenv run pymarkdown version >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to install new version of package to test."
		fi
		local new_installed_version
		new_installed_version=$(cat "${TEMP_FILE}")
		if [[ "${new_installed_version}" != "${VERSION_TO_INSTALL}" ]]; then
			complete_process 1 "Newly installed version (${new_installed_version}) does not equal requested version (${VERSION_TO_INSTALL})."
		fi
	fi

	echo "${VERSION_TO_INSTALL}" >"${INSTALLED_VERSION_FILE_NAME}"
}

create_test_file() {

	verbose_echo "{Creating test file for bulk performance testing.}"
	rm "${generated_test_markdown_file}"
	test ${generated_test_markdown_file}
	python "${data_source}" "${TEST_COUNT}" >"${generated_test_markdown_file}"
	test ${generated_test_markdown_file}

	verbose_echo "  Collecting test file stats."
	lines_in_test_file=$(wc -l <${generated_test_markdown_file})
	test_file_size_kb=$(du -k ${generated_test_markdown_file} | cut -f1)
	test_file_size_mb=$(du -s -k ${generated_test_markdown_file} | awk '{printf "%.3f\n", $1/1024}')
}

run_tests_and_collect_timing_results() {
	local test_repeat_number="${1}"

	verbose_echo "  Running performance test ${test_repeat_number}"
	start=$(date +%s.%N)
	pipenv run pymarkdown scan ${generated_test_markdown_file}
	end=$(date +%s.%N)
	duration=$(awk -v s="${start}" -v e="${end}" 'BEGIN {printf "%.1f", e - s}')

	if [[ ${test_repeat_number} -eq 1 ]]; then
		if [[ "${OUTPUT_FILE}" == "stdout" ]]; then
			echo "file,repeat,count,lines,size_kb,size_mb,duration"
		else
			echo "file,repeat,count,lines,size_kb,size_mb,duration" >"${OUTPUT_FILE}"
		fi
	fi
	if [[ "${OUTPUT_FILE}" == "stdout" ]]; then
		echo "${TEST_SOURCE},${test_repeat_number},${TEST_COUNT},${lines_in_test_file},${test_file_size_kb},${test_file_size_mb},${duration}"
	else
		echo "${TEST_SOURCE},${test_repeat_number},${TEST_COUNT},${lines_in_test_file},${test_file_size_kb},${test_file_size_mb},${duration}" >>"${OUTPUT_FILE}"
	fi

	if [[ ${test_repeat_number} -ne ${REPEAT_COUNT} ]]; then
		verbose_echo "  Sleeping for ${PAUSE_COUNT} seconds before next test."
		sleep "${PAUSE_COUNT}"
	fi
}

uninstall_and_exit() {

	verbose_echo "  Removing any artifacts from previous installation."
	remove_old_installation

	if [[ -f ${INSTALLED_VERSION_FILE_NAME} ]]; then
		if ! rm ${INSTALLED_VERSION_FILE_NAME} >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove existing '${INSTALLED_VERSION_FILE_NAME}'."
		fi
	fi
	if [[ -f ${generated_test_markdown_file} ]]; then
		if ! rm ${generated_test_markdown_file} >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			complete_process 1 "Unable to remove existing '${generated_test_markdown_file}'."
		fi
	fi

	exit 0
}

install_requested_version() {

	local current_installation=""
	if [[ -f "${INSTALLED_VERSION_FILE_NAME}" ]]; then
		current_installation=$(cat "${INSTALLED_VERSION_FILE_NAME}")
	fi

	if [[ ${FORCE_MODE} -eq 0 ]]; then
		verbose_echo "{Checking specified version (${VERSION_TO_INSTALL}) against current version (${current_installation}).}"
	else
		verbose_echo "{Forcing installation of specified version (${VERSION_TO_INSTALL}).}"
	fi
	if [[ ${FORCE_MODE} -eq 1 ]] || [[ "${current_installation}" != "${VERSION_TO_INSTALL}" ]]; then

		verbose_echo "  Removing any artifacts from previous package installation."
		remove_old_installation

		verbose_echo "  Installing new package version."
		install_new_version
	fi
}

post_start_check_parmeters() {

	if [[ ${OUTPUT_FILE} != "stdout" ]]; then
		if [[ -f "${OUTPUT_FILE}" ]]; then
			if ! [[ -w "${OUTPUT_FILE}" ]]; then
				complete_process 1 "Output file '${OUTPUT_FILE}' exists but is not writable."
			fi
		fi
		if ! touch "${OUTPUT_FILE}"; then
			complete_process 1 "Output file '${OUTPUT_FILE}' exists but is not writable."
		fi
	fi
}

# Parse any command line values.
parse_command_line "$@"

pre_start_check_parmeters

# Clean entrance into the script.
start_process

post_start_check_parmeters

if [[ ${UNINSTALL_MODE} -ne 0 ]]; then
	uninstall_and_exit
fi

install_requested_version

create_test_file

verbose_echo "{Running bulk performance tests against test file.}"
for repeat_index in $(seq 1 "${REPEAT_COUNT}"); do
	run_tests_and_collect_timing_results "${repeat_index}"
done

# Normal exit from the script.
complete_process 0
