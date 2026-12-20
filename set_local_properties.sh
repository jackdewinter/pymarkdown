#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "no title" 1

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
	echo "  -b,--bash-path          Path to the bash script, when executed from within Python scripts."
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
	# NEW_BASH_PATH=  Usually set, but do not so we can set it to empty.
	while (("$#")); do
		case "$1" in
		-b | --bash-path)
			# If we have another parameter.
			if [ "$#" -gt 1 ]; then

				# There is at least one more argument after $1
				if [[ ! "$2" =~ ^- ]]; then
					NEW_BASH_PATH="${2}"

				# Next parameter starts with a `-` character, so is going to be an option.
				else
					NEW_BASH_PATH=""
				fi

			# There is no next parameter, so must be setting to "".
			else
				NEW_BASH_PATH=""
			fi

			NEW_BASH_PATH="${2}"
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

	# NEW_BASH_PATH
}

display_local_properties_content() {
	BASH_EXEC=
	load_properties_from_file 1
	echo ""
	echo "Current Local Properties:"
	echo "  BASH_EXEC=${BASH_EXEC:-}"
	echo ""
}

# Parse any command line values and start the main script processing.
parse_command_line "$@"
start_process 0

# Main body of the script.

ANY_CHANGES=0

display_local_properties_content

if [[ -n "${NEW_BASH_PATH+x}" ]]; then
	if [[ "${NEW_BASH_PATH}" == "${BASH_EXEC}" ]]; then
		echo "New and old values for 'BASH_EXEC' are equal. Skipping change of this value."
	else
		echo "Changing local property 'BASH_EXEC' to '${NEW_BASH_PATH}'"
		BASH_EXEC="${NEW_BASH_PATH}"
		ANY_CHANGES=1
	fi
fi

if [[ ${ANY_CHANGES} -ne 0 ]]; then
	echo ""
	echo "Writing new 'local.properties' file."
	echo "BASH_EXEC=${NEW_BASH_PATH}" >"${TEMP_FILE}"
	cp "${TEMP_FILE}" local.properties

	echo ""
	display_local_properties_content
fi

# Normal exit from the script.
complete_process 0
