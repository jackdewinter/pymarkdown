#!/bin/bash

verbose_echo() {
	echo_text=${1:-}

	if [[ ! -n "${VERBOSE_MODE+isset}" ]] || [[ "${VERBOSE_MODE}" -ne 0 ]]; then
		echo "${echo_text}"
	fi
}

error_echo() {
	echo_text=${1:-}

	echo "${echo_text}" >&2
}

error_echo_and_exit() {
	echo_text=${1:-}

	echo "${echo_text}" >&2
	exit 1
}

if [[ "$0" = "${BASH_SOURCE[0]}" ]]; then
	error_echo_and_exit "Error: This script must be sourced, not executed directly." >&2
fi

perform_common_sh_initialization() {
	local script_title=${1:-Script}
	local number_of_temp_files_to_create=${2:-0}

	if [[ ! "${number_of_temp_files_to_create}" =~ ^[0-2]$ ]]; then
		error_echo_and_exit "Second parameter to the 'perform_common_sh_initialization' function must be '0', '1' or '2'."
	fi

	# The script name is the name of the script that called this script, which is always sourced.
	SCRIPT_NAME=$(basename -- "${BASH_SOURCE[1]}")

	SCRIPT_TITLE="${script_title}"

	if [[ "${number_of_temp_files_to_create}" -eq 1 ]]; then
		TEMP_FILE=$(mktemp "/tmp/${SCRIPT_NAME}.XXXXXXXXX")
	elif [[ "${number_of_temp_files_to_create}" -eq 2 ]]; then
		TEMP_FILE=$(mktemp "/tmp/${SCRIPT_NAME}.XXXXXXXXX")
		TEMP_FILE2=$(mktemp "/tmp/${SCRIPT_NAME}.XXXXXXXXX")
	fi

	trap cleanup_function EXIT
}

# Start the main part of the script off with a title.
start_process() {
	local SHOW_CURRENT_DIRECTORY_MESSAGE=${1:-1}

	if [[ ! -n "${SCRIPT_DIR+isset}" ]]; then
		complete_process 1 "Variable 'SCRIPT_DIR' must exist before 'start_process' is called."
	fi
	if [[ ! -n "${TEMP_FILE+isset}" ]]; then
		complete_process 1 "Variable 'TEMP_FILE' must exist before 'start_process' is called."
	fi

	if [[ ${DEBUG_MODE} -ne 0 ]]; then
		set -x
	fi

	if [[ "${SHOW_CURRENT_DIRECTORY_MESSAGE}" -ne 0 ]]; then
		verbose_echo "Saving current directory prior to execution."
	fi

	if pushd "${SCRIPT_DIR}" >"${TEMP_FILE}" 2>&1; then
		DID_PUSH_PWD=1
	else
		cat_temp_file_and_complete_process 1 "Script cannot save the current directory before proceeding."
	fi

	local script_name="Script"
	if [[ -n "${SCRIPT_TITLE+isset}" ]]; then
		script_name="${SCRIPT_TITLE}"
	fi
	if [[ -n "${script_name}" ]] && [[ "${script_name}" != "no title" ]]; then
		verbose_echo "${SCRIPT_TITLE}..."
	fi
}

# Perform any cleanup required by the script.
# shellcheck disable=SC2329
cleanup_function() {

	# If the temp file was used, get rid of it.
	if [[ -n "${TEMP_FILE+isset}" ]]; then
		if [[ -f "${TEMP_FILE}" ]]; then
			rm "${TEMP_FILE}"
		fi
	fi
	if [[ -n "${TEMP_FILE2+isset}" ]]; then
		if [[ -f "${TEMP_FILE2}" ]]; then
			rm "${TEMP_FILE2}"
		fi
	fi

	# Restore the original code page if modified and on windows.
	if [[ -n "${CODE_PAGE_NUM+isset}" ]]; then
		if [[ -n "${CODE_PAGE_NUM}" ]]; then
			chcp.com "${CODE_PAGE_NUM}" >/dev/null 2>&1
		fi
	fi
	if [[ -n "${OLD_PYTHONIOENCODING+isset}" ]]; then
		export PYTHONIOENCODING=${OLD_PYTHONIOENCODING}
		unset PYTHONIOENCODING
	fi

	# Restore the current directory if it was pushed.
	if [[ -n "${DID_PUSH_PWD+isset}" ]]; then
		popd >/dev/null 2>&1 || exit
	fi
}

# Simple function to stop the process with information about why it stopped.
complete_process() {
	local SCRIPT_RETURN_CODE=${1}
	local COMPLETE_REASON=${2:-}
	local FORCE_VERBOSE=${3:-0}

	if [[ -n "${COMPLETE_REASON}" ]]; then
		if [[ ${FORCE_VERBOSE} -ne 0 ]]; then
			verbose_echo "${COMPLETE_REASON}"
		else
			echo "${COMPLETE_REASON}"
		fi
	fi

	local script_name="Script"
	if [[ -n "${SCRIPT_TITLE+isset}" ]]; then
		script_name="${SCRIPT_TITLE}"
	fi
	if [[ -n "${script_name}" ]] && [[ "${script_name}" != "no title" ]]; then
		if [[ "${SCRIPT_RETURN_CODE}" -ne 0 ]]; then
			echo ""
			echo "${script_name} failed."
		else
			verbose_echo ""
			verbose_echo "${script_name} succeeded."
		fi
	fi
	exit "${SCRIPT_RETURN_CODE}"
}

cat_temp_file_and_complete_process() {
	local SCRIPT_RETURN_CODE=${1}
	local COMPLETE_REASON=${2:-}
	local FORCE_VERBOSE=${3:-0}

	if [[ -f "${TEMP_FILE}" ]]; then
		cat "${TEMP_FILE}"
	fi
	complete_process "$@"
}

load_properties_from_file() {
	local read_local_properties_if_exists=${1:-0}

	if [[ ! -n "${SCRIPT_DIR+isset}" ]]; then
		complete_process 1 "Variable 'SCRIPT_DIR' must exist before 'load_properties_from_file' is called."
	fi

	local current_property_file
	local project_property_file_path
	if [[ ${read_local_properties_if_exists} -eq 0 ]]; then
		current_property_file=project.properties
		project_property_file_path="${SCRIPT_DIR}/${current_property_file}"
		if [[ ! -f "${project_property_file_path}" ]]; then
			complete_process 1 "File 'project.properties' must exist in the project's root directory."
		fi
	else
		current_property_file=local.properties
		verbose_echo "{Looking for 'local.properties' file...}"
		project_property_file_path="${SCRIPT_DIR}/${current_property_file}"
		if [[ ! -f "${project_property_file_path}" ]]; then
			project_property_file_path=""
		fi
	fi

	if [[ -n "${project_property_file_path}" ]]; then
		verbose_echo "{Loading '${current_property_file}' file...}"
		while IFS='=' read -r key_value; do
			if [[ ${key_value} == \#* ]]; then
				continue
			fi
			key=$(echo "${key_value}" | cut -d '=' -f1)
			value=$(echo "${key_value}" | cut -d '=' -f2-)
			export "${key}=${value}"
		done <"${project_property_file_path}"

		if [[ "${current_property_file}" == "project.properties" ]] && [[ -z ${PYTHON_MODULE_NAME} ]]; then
			complete_process 1 "Property 'PYTHON_MODULE_NAME' must be defined in the project.properties file."
		fi
	fi
}

# shellcheck disable=SC2329
detect_windows() {
	local uname_out
	uname_out="$(uname -s 2>/dev/null)"

	case "${uname_out}" in
	CYGWIN* | MINGW* | MSYS*)
		echo "Windows (Native Bash via Cygwin/MSYS/Git Bash)"
		return 0
		;;
	Linux*)
		# Check if it's WSL
		if grep -qi microsoft /proc/version 2>/dev/null; then
			echo "Windows (WSL)"
			return 0
		fi
		;;
	esac

	echo "Not Windows"
	return 1
}

set_code_page_to_utf_if_windows() {
	# Ensure UTF-8 code page on Windows and a way to get back to the original code page.
	# Both tools have issues with UTF-8 on Windows unless these are applied.
	CODE_PAGE_NUM=
	if detect_windows >/dev/null 2>&1; then
		code_page=$(chcp.com)
		CODE_PAGE_NUM=$(echo "${code_page}" | awk '{print $4}')
	fi
	OLD_PYTHONIOENCODING=${PYTHONIOENCODING}
	export PYTHONIOENCODING=utf-8
}

# shellcheck disable=SC2034 # Variable intentionally unused for external reference
get_bash_executable_path() {

	# Get the executable path for the current bash shell if it is not set in .properties files.
	if [[ -z "${BASH_EXEC:-}" ]]; then
		BASH_EXEC=${BASH}
		if [[ ${MSYSTEM:-} =~ ^MINGW(64|32)$ ]]; then
			WINPID=$(ps -p $$ | awk 'NR ==2{print $4}')
			if [[ -z ${WINPID} ]]; then
				echo "Cannot get Windows PID for Bash shell."
				exit 1
			fi
			BASH_EXEC="$(wmic process where "ProcessID=${WINPID}" get ExecutablePath | sed -n 2p | sed 's/\\/\\\\/g')"
		fi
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

# Set the script mode to "strict".
# http://redsymbol.net/articles/unofficial-bash-strict-mode/ without the fail fast.
set -euo pipefail

LOCAL_PYTHON_PATH="python"
# shellcheck disable=SC2034 # Variable intentionally unused for external reference
LOCAL_INSIDE_PIPENV_PYTHON_PATH="python"

# shellcheck disable=SC2034 # Variable intentionally unused for external reference
LOCAL_PIP_PATH="${LOCAL_PYTHON_PATH} -m pip"
# shellcheck disable=SC2034 # Variable intentionally unused for external reference
LOCAL_PIPENV_PATH="${LOCAL_PYTHON_PATH} -m pipenv"

# bash
