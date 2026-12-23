#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Deploy bulk performance scripts" 1

# Set up any project based local script variables.
REMOTE_DEPLOYMENT_MARKER_FILE=perf/deployed_performance_tests.txt
GENERATORS_DIRECTORY_SUFFIX="/generators"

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
	echo "  -d,--directory          Directory to deploy the batch performance scripts to."
	echo "  -u,--undeploy           Undeploy the performance scripts and artifacts."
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
	DEPLOY_DIRECTORY=
	UNDEPLOY_MODE=0
	while (("$#")); do
		case "$1" in
		-d | --directory)
			if [ -z "${2:-}" ]; then
				show_usage 1 "Error: Argument ${1} must be followed by the directory to deploy to."
			fi
			DEPLOY_DIRECTORY="${2}"
			shift
			shift
			;;
		-u | --undeploy)
			UNDEPLOY_MODE=1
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
			show_usage 1 "Error: Unsupported flag ${1}"
			;;
		*) # preserve positional arguments
			show_usage 1 "Error: Unsupported parameter ${1}"
			;;
		esac
	done
}

undeploy_performance_script() {

	verbose_echo "  Attempting to remove remote performance script."
	local deploy_script_path=${ACTIVE_DEPLOY_DIRECTORY}/init.sh
	if [[ ! -f ${deploy_script_path} ]]; then
		verbose_echo "    Deployed performance script not present. Assuming interupted undeploy and skipping."
	else
		local deploy_args=()
		if [[ ${VERBOSE_MODE} -eq 0 ]]; then
			deploy_args+=("-q")
		fi
		if [[ ${DEBUG_MODE} -ne 0 ]]; then
			deploy_args+=("-x")
		fi

		verbose_echo "    Deployed performance script found. Invoking to remove artifacts."
		if ! "${deploy_script_path}" "${deploy_args[@]}" --uninstall >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			echo "      Script provided uninstall failed. Assuming interupted undeploy and continuing."
		else

			verbose_echo "    Removing performance script."
			if ! rm "${deploy_script_path}" >"${TEMP_FILE}" 2>&1; then
				cat "${TEMP_FILE}"
				echo "      Removal of performance script '${deploy_script_path}' failed. Assuming interupted undeploy and continuing."
			fi
		fi
	fi
}

remove_performance_generators() {

	verbose_echo "  Attempting to remove remote performance generators."
	deployed_generators_directory="${ACTIVE_DEPLOY_DIRECTORY}""${GENERATORS_DIRECTORY_SUFFIX}"
	if ! rm -rf "${deployed_generators_directory}" >"${TEMP_FILE}" 2>&1; then
		cat "${TEMP_FILE}"
		echo "    Cannot remove performance generators in '${deployed_generators_directory}'."
	fi
}

remove_virtual_environment() {

	verbose_echo "  Attempting to remove remote virtual environment."
	deployed_venv_directory=${ACTIVE_DEPLOY_DIRECTORY}/.venv
	if ! rm -rf "${deployed_venv_directory}" >"${TEMP_FILE}" 2>&1; then
		cat "${TEMP_FILE}"
		echo "    Cannot remove virtual environment in '${deployed_venv_directory}'."
	fi
}

undeploy_mode() {

	verbose_echo "{Attempting undeployment of remote artifacts.}"

	# ${deploy_script_path}
	undeploy_performance_script

	# ${deployed_generators_directory}
	remove_performance_generators

	# ${deployed_venv_directory}
	remove_virtual_environment

	verbose_echo "  Checking for removal of all deployed artifacts."
	if [[ ! -f ${deploy_script_path} ]] && [[ ! -d ${deployed_generators_directory} ]] && [[ ! -d ${deployed_venv_directory} ]]; then
		verbose_echo "  Removing local marker file that point to remote directory."
		if ! rm ${REMOTE_DEPLOYMENT_MARKER_FILE} >"${TEMP_FILE}" 2>&1; then
			cat "${TEMP_FILE}"
			echo "    Cannot remove local marker file '${REMOTE_DEPLOYMENT_MARKER_FILE}'."
		fi
	else
		echo "    One or more of the deployed script (${deploy_script_path}), deployed generators (${deployed_generators_directory}), or the deployed virtual environment (${deployed_venv_directory}) cannot be removed."
	fi

	complete_process 0 "Deployment detected and was completely uninstalled. Note that the remote deployment directory '${ACTIVE_DEPLOY_DIRECTORY}' itself was not removed."
}

remote_deployment_marker_file_is_present() {

	verbose_echo "{Remote deployment detected. Determining remote deployment directory.}"
	ACTIVE_DEPLOY_DIRECTORY=$(cat "${REMOTE_DEPLOYMENT_MARKER_FILE}")
	if [[ ! -n ${ACTIVE_DEPLOY_DIRECTORY} ]]; then
		complete_process 1 "PyMarkdown deployed performance directory '${ACTIVE_DEPLOY_DIRECTORY}' was not specified. how to fix?"
	fi
	if [[ ! -d ${ACTIVE_DEPLOY_DIRECTORY} ]]; then
		complete_process 1 "PyMarkdown deployed performance directory '${ACTIVE_DEPLOY_DIRECTORY}' does not exist. how to fix?"
	fi
	if [[ "${ACTIVE_DEPLOY_DIRECTORY}" == */ ]]; then
		ACTIVE_DEPLOY_DIRECTORY="${ACTIVE_DEPLOY_DIRECTORY%/}"
	fi

	if [[ ${UNDEPLOY_MODE} -ne 0 ]]; then
		undeploy_mode
	fi

	if [[ -n ${DEPLOY_DIRECTORY} ]]; then
		verbose_echo "  Verifying command-line directory matches remote deployment directory."
		if [[ "${DEPLOY_DIRECTORY}" == */ ]]; then
			DEPLOY_DIRECTORY="${DEPLOY_DIRECTORY%/}"
		fi

		if [[ "{$}DEPLOY_DIRECTORY}" != "${ACTIVE_DEPLOY_DIRECTORY}" ]]; then
			complete_process 1 "Active deployed performance directory '${ACTIVE_DEPLOY_DIRECTORY}' and specified deploy performance directory '${DEPLOY_DIRECTORY}' are different. TBD"
		fi
	fi
}

remote_deployment_marker_file_is_not_present() {

	verbose_echo "{Remote deployment not detected. Verifying conditions for deployment.}"

	if [[ ${UNDEPLOY_MODE} -ne 0 ]]; then
		complete_process 0 "Remote deployment not detected for specified undeployment. Exitting as nothing to do." 1
	fi

	if [[ -z "${DEPLOY_DIRECTORY}" ]]; then
		complete_process 1 "Required directory to deploy to, specified by -d/--directory, is not present."
	fi

	if [[ "${DEPLOY_DIRECTORY}" == */ ]]; then
		DEPLOY_DIRECTORY="${DEPLOY_DIRECTORY%/}"
	fi

	if [[ ! -d "${DEPLOY_DIRECTORY}" ]]; then
		if ! mkdir -p "${DEPLOY_DIRECTORY}" >"${TEMP_FILE}" 2>&1; then
			cat_temp_file_and_complete_process 1 "Cannot create directory to deploy to, specified by -d/--directory."
		fi
	fi

	ACTIVE_DEPLOY_DIRECTORY="${DEPLOY_DIRECTORY}"
}

deploy_remotely() {

	verbose_echo "{Deploying to remote directory '${ACTIVE_DEPLOY_DIRECTORY}'.}"

	verbose_echo "  Copying files to remote directory."
	if ! cp perf/init.sh "${ACTIVE_DEPLOY_DIRECTORY}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Cannot copy performance script to remote deployment directory."
	fi
	if ! mkdir -p "${ACTIVE_DEPLOY_DIRECTORY}""${GENERATORS_DIRECTORY_SUFFIX}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Cannot create performance generators directory within the remote deployment directory."
	fi
	if ! cp perf/generators/*.py "${ACTIVE_DEPLOY_DIRECTORY}""${GENERATORS_DIRECTORY_SUFFIX}" >"${TEMP_FILE}" 2>&1; then
		cat_temp_file_and_complete_process 1 "Cannot copy performance generators to remote deployment directory."
	fi

	verbose_echo "  Writing local marker file to point to remote directory."
	if ! echo "${ACTIVE_DEPLOY_DIRECTORY}" >${REMOTE_DEPLOYMENT_MARKER_FILE} 2>"${TEMP_FILE}"; then
		cat_temp_file_and_complete_process 1 "Cannot write local marker file to remote deployment directory."
	fi
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# Main body of the script.
if [[ -f ${REMOTE_DEPLOYMENT_MARKER_FILE} ]]; then
	remote_deployment_marker_file_is_present
else
	remote_deployment_marker_file_is_not_present
fi

deploy_remotely

# Normal exit from the script.
complete_process 0
