#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Creation of application package" 1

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
	echo "  Package up the application into a wheel suitable for publishing."
	echo ""
	echo "Flags:"
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
	echo ""
	echo "Note:"
	echo "    This script only creates the release artifacts. It does not publish them to"
	echo "    any artifact repositories, like pypi.org."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	VERBOSE_MODE=1
	DEBUG_MODE=0
	while (("$#")); do
		case "${1}" in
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

# Check the packaging before we use it.
# check_with_pyroma() {

# 	if [[ "${VERBOSE_MODE}" -ne 0 ]]; then
# 		echo "Checking the application packaging against standards."
# 	fi
# 	if ! ${LOCAL_PIPENV_PATH} run pyroma -n 10 "${SCRIPT_DIR}" >"${TEMP_FILE}" 2>&1; then
# 		cat_temp_file_and_complete_process 1 "Packaging script did not pass 'pyroma' inspection."
# 	fi
# }

# Remove the previous artifacts to allow us to do this cleanly and predictably.
remove_previous_packaging_directories() {

	verbose_echo "Removing old directories."
	if ! rm -rf "${SCRIPT_DIR}"/dist >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Unable to remove old 'dist' directories."
	fi
	if ! rm -rf "${SCRIPT_DIR}"/build >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Unable to remove old 'build' directories."
	fi
	if ! rm -rf "${SCRIPT_DIR}"/"${PYTHON_MODULE_NAME}.egg-info" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Unable to remove old '*.egg-info' directories."
	fi
}

# Create the packaging required to be able to publish the application.
create_package() {

	verbose_echo "Creating package tarball, with output to '${SCRIPT_DIR}/report/dist.log'."
	if ! [[ -d "${SCRIPT_DIR}/report/" ]]; then
		if ! mkdir -p "${SCRIPT_DIR}/report/" >"${TEMP_FILE}" 2>&1; then
			complete_process 1 "Cannot ensure that report directory '${SCRIPT_DIR}/report/' exists."
		fi
	fi

	if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} -Im build >"${TEMP_FILE}" 2>&1; then
		cat "${SCRIPT_DIR}/report/dist.log"
		complete_process 1 "Package tarball creation failed."
	fi

	# if [ "${VERBOSE_MODE}" -ne 0 ]; then
	# 	echo "Creating package wheel. Logging output to '${SCRIPT_DIR}/report/wheel.log'."
	# fi
	# if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} setup.py bdist_wheel >"${SCRIPT_DIR}/report/wheel.log"; then
	# 	cat "${SCRIPT_DIR}/report/wheel.log"
	# 	complete_process 1 "Package wheel creation failed."
	# fi
}

# Inspect the built package with twine to make sure it follows standards.
check_package_with_twine() {

	verbose_echo "Checking the application package against standards."
	if ! ${LOCAL_PIPENV_PATH} run twine check dist/* >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Application package did not pass 'twine' inspection."
	fi
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
load_properties_from_file
start_process

# Main body of the script.

# check_with_pyroma

remove_previous_packaging_directories

create_package

check_package_with_twine

# Normal exit from the script.
complete_process 0
