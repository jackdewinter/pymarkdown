#!/usr/bin/env bash

# Common script setup.
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &>/dev/null && pwd)
source "${SCRIPT_DIR}"/common.sh
perform_common_sh_initialization "Running project tests" 1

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
	echo "  Upload a packaged release to a repository, such as pypi.org."
	echo ""
	echo "Flags:"
	echo "  -q,--quiet              Do not display detailed information during execution."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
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

# Parse any command line values and start the main script processing.
parse_command_line "$@"
load_properties_from_file
start_process

# Main body of the script.

if ! ${LOCAL_PYTHON_PATH} utils/verify_package_release.py "${PYTHON_PACKAGE_NAME}" "${SCRIPT_DIR}/dist"; then
	complete_process 1 "Validation of 'dist' package directory failed.  Run 'package-release.sh' before trying again."
fi

# TODO https://www.bing.com/search?q=python+%22twine+upload%22+dry+run+mode%3F&form=ANNTH1&refig=6b249a2bb21944cdb5832c56e06a3b65&pc=U531
# https://github.com/pypi/warehouse
if ! ${LOCAL_PIPENV_PATH} run ${LOCAL_INSIDE_PIPENV_PYTHON_PATH} -m twine upload --config-file ../.pypirc --repository pypi dist/*; then
	complete_process 1 "Publishing of package failed."
fi

# Normal exit from the script.
complete_process 0
