#!/usr/bin/env bash
# Wrapper to run the installer with polkit/pkexec.
# This will prompt the active user graphically for authentication.
# Usage (from project root):
#   ./scripts/run_install_with_pkexec.sh
set -euo pipefail
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
INSTALL_SCRIPT="$SCRIPT_DIR/install_system_deps.sh"
if [[ ! -f "$INSTALL_SCRIPT" ]]; then
  echo "Installer not found: $INSTALL_SCRIPT" >&2
  exit 1
fi

if ! command -v pkexec >/dev/null 2>&1; then
  echo "pkexec not available on this system. Run the script with sudo instead: sudo $INSTALL_SCRIPT" >&2
  exit 1
fi

# Invoke the installer via pkexec (interactive auth will be requested by polkit)
exec pkexec "$INSTALL_SCRIPT"
