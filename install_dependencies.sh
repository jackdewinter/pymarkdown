#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Verifying and installing project dependencies" 1

# Set up any project based local script variables.
PROVENENCE_PATH="${SCRIPT_DIR}/.venv/.provenence"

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
	echo "  Installs the dependencies for the project."
	echo ""
	echo "Flags:"
	echo "  -f,--force-reset <ver>  Force a reset of the virtual environment, with an optional python version to reset to."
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
	FORCE_RESET_MODE=0
	RESET_PYTHON_VERSION=
	while (("$#")); do
		case "$1" in
		-f | --force-reset)
			FORCE_RESET_MODE=1
			temp_version=${2:-0}
			if [[ ${temp_version} == 3* ]]; then
				RESET_PYTHON_VERSION=${temp_version}
				shift
			fi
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
			error_echo "Error: Unsupported flag '${1}'."
			show_usage 1
			;;
		*) # unsupported positional arguments
			error_echo "Error: Unsupported positional argument '${1}'."
			show_usage 1
			;;
		esac
	done
}

remove_virtual_environment() {

	RESET_PIPFILE=0
	verbose_echo "{Forcing a hard reset of the virtual environment.}"
	if ! VENV_DIR=$(${LOCAL_PIPENV_PATH} --venv); then
		verbose_echo "{Virtual environment was not established.  Reset not required. Proceeding to setup virtual environment.}"
		RESET_PIPFILE=1
	fi

	if [[ ${RESET_PIPFILE} -eq 0 ]]; then
		if ! [[ -d "${VENV_DIR}/S2" ]]; then
			verbose_echo "{Creating temporary directory '${VENV_DIR}/S2' for move test.}"
			if ! mkdir "${VENV_DIR}/S2"; then
				complete_process 1 "{Cannot mkdir test directory for virtual environment lock test.}"
			fi
		fi

		verbose_echo "{Executing move test to see if one or more files in directory '${VENV_DIR}' are locked.}"
		if ! mv "${VENV_DIR}/Scripts" "${VENV_DIR}/S2" >"${TEMP_FILE}"; then
			cat "${TEMP_FILE}"
			error_echo "  {One or more directories in ${VENV_DIR} are locked.}"
			error_echo "  {Close any open IDEs or shells in that directory and try again.}"
			error_echo "  {If lock persists, try '${LOCAL_PIPENV_PATH} --rm' to try and force the lock to be released.}"
			complete_process 1
		fi

		verbose_echo "{Removing previous Pipenv environment.}"
		if ! rm -rf "${VENV_DIR}" >"${TEMP_FILE}" 2>&1; then
			cat_temp_file_and_complete_process 1 "Cannot remove previous virtual environment (.venv) directory."
		fi

		if ! [[ -d ${VENV_DIR} ]]; then
			verbose_echo "{Virtual environment directory has been removed successfully.}"
			RESET_PIPFILE=1
		else
			echo "  {One or more directories in ${VENV_DIR} are locked.}"
			echo "  {Close any open IDEs or shells in that directory and try again.}"
			echo "  {If lock persists, try '${LOCAL_PIPENV_PATH} --rm' to try and force the lock to be released.}"
			complete_process 1
		fi
	fi

	mkdir -p .venv

	if [[ -z ${RESET_PYTHON_VERSION} ]]; then
		RESET_PYTHON_VERSION=$(${LOCAL_PYTHON_PATH} utils/extract_python_version_from_pipfile.py)
	fi
}

check_for_unsychronized_virtual_environment() {

	RESET_PIPFILE=0

	# To allow for the possibility of the virtual environment being moved,
	# check the provenance of the virtual environment against the current provenance.
	# If they do not match, then we will reset the virtual environment to be safe.
	CURRENT_PROVENANCE="$(pwd)"
	VENV_PROVENANCE=""
	if [[ -f ${PROVENENCE_PATH} ]]; then
		VENV_PROVENANCE=$(<"${PROVENENCE_PATH}")
	fi
	if [[ "${VENV_PROVENANCE}" != "${CURRENT_PROVENANCE}" ]]; then
		verbose_echo "{Location of virtual environment changed.}"
		RESET_PIPFILE=1
	fi

	# Check to see if the Pipfile and Pipfile.lock files are in sync with each other.
	# If not, we will reset the virtual environment to be safe.
	if [[ ${RESET_PIPFILE} -eq 0 ]]; then
		set +e
		echo "${LOCAL_PYTHON_PATH} utils/find_outdated_piplock_file.py >${TEMP_FILE} 2>&1"
		${LOCAL_PYTHON_PATH} utils/find_outdated_piplock_file.py >"${TEMP_FILE}" 2>&1
		OUTDATED_PIPLOCK_RETCODE=$?
		cat "${TEMP_FILE}"
		if [[ ${OUTDATED_PIPLOCK_RETCODE} -eq 2 ]]; then
			cat_temp_file_and_complete_process 1 "{Analysis of project cannot proceed without a Pipfile.}"
		fi
		if [[ ${OUTDATED_PIPLOCK_RETCODE} -ne 0 ]]; then
			verbose_echo "{Virtual environment files 'Pipfile' and 'Pipfile.lock' are not in sync with each other.}"
			RESET_PIPFILE=1
		fi
		set -e
	fi

	if [[ ${RESET_PIPFILE} -ne 0 ]]; then
		RESET_PYTHON_VERSION=$(${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
	fi
}

synchronize_virtual_environment() {

	verbose_echo "{Syncing python packages in virtual environment.}"
	rm Pipfile.lock >/dev/null 2>&1
	if ! ${LOCAL_PIPENV_PATH} lock --python "${RESET_PYTHON_VERSION}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Creating new Pipfile.lock file failed.}"
	fi
	if ! ${LOCAL_PIPENV_PATH} update -d >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "{Updating with new Pipfile.lock file failed.}"
	fi

	pwd >"${PROVENENCE_PATH}"

	verbose_echo "{Python packages in virtual environment synced.}"
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process

# Main body of the script.

if [[ ${FORCE_RESET_MODE} -ne 0 ]]; then
	remove_virtual_environment
else
	check_for_unsychronized_virtual_environment
fi

if [[ ${RESET_PIPFILE} -ne 0 ]]; then
	synchronize_virtual_environment
fi

# Normal exit from the script.
complete_process 0
