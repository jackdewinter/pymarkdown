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
	echo "  Reapply the templating used to create the project, if required."
	echo ""
	echo "Flags:"
	echo "  -g,--generate           Generate default configuration file."
	echo "  -l,--list               List mode."
	echo "  -f,--force              Force the template to be re-applied, even if synced."
	echo "  -v,--verbose            Verbose mode."
	echo "  -x,--debug              Display debug information about the script as it executes."
	echo "  -h,--help               Display this help text."
	echo ""

	exit "${return_code_to_use}"
}

# Parse the command line.
parse_command_line() {

	VERBOSE_MODE=0
	FORCE_MODE=
	LIST_MODE=
	GENERATE_MODE=
	DEBUG_MODE=0
	while (("$#")); do
		case "$1" in
		-g | --generate)
			GENERATE_MODE=--generate-config
			shift
			;;
		-l | --list)
			LIST_MODE=--list
			shift
			;;
		-f | --force)
			FORCE_MODE=-f
			shift
			;;
		-v | --verbose)
			VERBOSE_MODE=1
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
start_process 0

# Main body of the script.

echo "ADD WARNING TO MAKE SURE ALL FILES COMMITTTED BEFORE, ASK FOR YES, EXPLAIN WHY"

# rem Capture the Hashes for the two Pipfiles before any changes.
# @For /F Delims^= %%G In ('""%__AppDir__%certutil.exe" -HashFile "Pipfile"|"%__AppDir__%find.exe" /V ":""')Do @Set "PIPFILE_SHA1=%%G"

verbose_echo "{Applying re-template operation to project.}"

echo "{Applying template.}"
if ! ${LOCAL_PIPENV_PATH} run cookieslicer --output-directory . --source-directory /c/enlistments/template/applications ${LIST_MODE} ${FORCE_MODE} ${GENERATE_MODE} --project-name "${PYTHON_MODULE_NAME}"; then
	complete_process 1 "{Applying template to existing directory failed.}"
fi

# rem Capture the Hashes for the two Pipfiles after any changes.
# @For /F Delims^= %%G In ('""%__AppDir__%certutil.exe" -HashFile "Pipfile"|"%__AppDir__%find.exe" /V ":""')Do @Set "NEW_PIPFILE_SHA1=%%G"

verbose_echo "{PipFile hash before !PIPFILE_SHA1! and after !NEW_PIPFILE_SHA1!.}"
# if not [!PIPFILE_SHA1!] == [!NEW_PIPFILE_SHA1!] (
#     goto need_sync
# )

verbose_echo "{Pipfile hash has not changed.  Recreation and resync of packages not required.}"
# goto success_end

# :need_sync
# echo {Pipfile hashes have changed.  Recreation and resync of packages required.}
# echo {Please exit any open instances of VSCode before pressing a key.}
# echo {Failure to exit any such Python instances will cause the recreate and resync to fail.}
# timeout /t -1

verbose_echo "{Clearing old lock file and virtual environment.}"
# erase Pipfile.lock
# ${LOCAL_PIPENV_PATH} --rm

verbose_echo "{Creating new lock file and virtual environment.}"

# ${LOCAL_PIPENV_PATH} lock
# ${LOCAL_PIPENV_PATH} sync -d

# Normal exit from the script.
complete_process 0
