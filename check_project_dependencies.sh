#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Analyzing project dependencies" 2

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
	echo "  Check for updates to project dependencies managed via pipenv and pre-commit."
	echo ""
	echo "Flags:"
	echo "  -u,--upgrade            Upgrade the dependencies to the latest versions. (default is check only)"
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
	CHECK_MODE=1
	while (("$#")); do
		case "$1" in

		-u | --upgrade)
			CHECK_MODE=0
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

check_requirements_for_updates() {
	local PACKAGE_TYPE=${1}
	local DEV_FLAG=${2:-}

	verbose_echo "  Checking ${PACKAGE_TYPE} packages section of Pipfile..."
	verbose_echo "    Exporting ${PACKAGE_TYPE} packages section into requirements file."
	# shellcheck disable=SC2086  # Double quote to prevent splitting and globbing.
	if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} utils/generate_requirements_file.py ${DEV_FLAG} >"${TEMP_FILE2}"; then
		complete_process 1 "Error occurred generating ${PACKAGE_TYPE} requirements file."
	fi

	verbose_echo "    Checking ${PACKAGE_TYPE} packages requirements file."
	if ! ${LOCAL_PIPENV_PATH} run pcu "${TEMP_FILE2}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Error occurred checking Pipfile packages updates."
	fi

	# shellcheck disable=SC2086  # Double quote to prevent splitting and globbing.
	if ! PIPFILE_PACKAGES_NEEDING_UPDATING=$(${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} utils/count_remaining_pcu_packages.py ${DEV_FLAG} "${TEMP_FILE}"); then
		complete_process 1 "Error occurred checking filtered Pipfile packages."
	fi
	if [[ "${PIPFILE_PACKAGES_NEEDING_UPDATING}" != "0" ]]; then
		verbose_echo "---Requested Changes---"
		cat "${TEMP_FILE}"
		verbose_echo "-----------------------"

		verbose_echo "      ${PIPFILE_PACKAGES_NEEDING_UPDATING} Pipfile packages are eligible for updating."
		# shellcheck disable=SC2086  # Double quote to prevent splitting and globbing.
		${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} utils/count_remaining_pcu_packages.py ${DEV_FLAG} "${TEMP_FILE}" --list
		NEED_UPDATE=1
	fi
}

perform_updates() {
	local PACKAGE_TYPE=${1}
	local DEV_FLAG=${2:-}
	local IMPORT_FLAGS=${3:-}

	verbose_echo "  Updating ${PACKAGE_TYPE} packages section of Pipfile..."
	verbose_echo "    Exporting ${PACKAGE_TYPE} packages section into requirements file."
	# shellcheck disable=SC2086  # Double quote to prevent splitting and globbing.
	if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} utils/generate_requirements_file.py ${DEV_FLAG} >"${TEMP_FILE2}"; then
		complete_process 1 "Error occurred generating ${PACKAGE_TYPE} requirements file."
	fi

	verbose_echo "    Upgrading ${PACKAGE_TYPE} packages requirements file."
	if ! ${LOCAL_PIPENV_PATH} run pcu --upgrade "${TEMP_FILE2}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Error occurred updating Pipfile packages."
	fi

	verbose_echo "    Importing upgraded requirements file back into ${PACKAGE_TYPE} packages section."
	# shellcheck disable=SC2086  # Double quote to prevent splitting and globbing.
	if ! ${LOCAL_PIPENV_PATH} install -r "${TEMP_FILE2}" ${IMPORT_FLAGS} >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Error occurred installing updated ${PACKAGE_TYPE} packages into pipenv."
	fi
}

check_dependencies() {
	verbose_echo "Checking for Pre-Commit package updates..."
	NEED_UPDATE=0
	if ! ${LOCAL_PIPENV_PATH} run pre-commit-update --dry-run >"${TEMP_FILE}" 2>&1; then
		verbose_echo "One or more Pre-Commit packages are eligible for updating."
		verbose_echo "---Requested Changes---"
		cat "${TEMP_FILE}"
		verbose_echo "-----------------------"
		NEED_UPDATE=1
	fi

	verbose_echo "Checking for Pipfile package updates..."

	check_requirements_for_updates "standard" ""
	check_requirements_for_updates "development" "--dev"

	verbose_echo ""
	if [[ ${NEED_UPDATE} -eq 0 ]]; then
		verbose_echo "All project dependencies are up to date."
	else
		complete_process 2 "One or more project dependencies can be updated."
	fi
}

attempt_to_update_dependencies() {
	verbose_echo "Performing any required Pre-Commit package updates..."
	if ! ${LOCAL_PIPENV_PATH} run pre-commit-update >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Error occurred updating Pre-Commit packages."
	fi

	verbose_echo "Performing any required Pipfile package updates..."

	perform_updates "standard" "" ""
	perform_updates "development" "--dev" "--categories=dev-packages"
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# Main body of the script.

set_code_page_to_utf_if_windows

if [[ ${CHECK_MODE} -eq 1 ]]; then
	check_dependencies
else
	attempt_to_update_dependencies
fi

# Normal exit from the script.
complete_process 0
