#!/usr/bin/env bash
# Non-interactive system changes script for local execution only.
# This script was created by the agent but WILL NOT be executed by it.
# Usage (locally):
#   export AG_SUDO_PASSWORD='<your password>'
#   bash scripts/apply_system_changes.sh
# It expects AG_SUDO_PASSWORD to be set in the environment. It will not
# hardcode or echo any password itself.

set -euo pipefail
LOG_DIR="$HOME/antigravity-isolation/logs"
mkdir -p "$LOG_DIR"
LOGFILE="$LOG_DIR/apply_system_changes_$(date +%Y%m%d_%H%M%S).log"

# Helper to run elevated command non-interactively using AG_SUDO_PASSWORD
run_elev() {
  if [[ -z "${AG_SUDO_PASSWORD:-}" ]]; then
    echo "AG_SUDO_PASSWORD not set. Export it first: export AG_SUDO_PASSWORD='<password>'" | tee -a "$LOGFILE"
    return 2
  fi
  cmd=("$@")
  echo "RUN: sudo -S <<< \"[REDACTED_PASSWORD]\" ${cmd[*]}" | tee -a "$LOGFILE"
  # Use a here-string to pass the password to sudo -S
  sudo -S <<< "$AG_SUDO_PASSWORD" "${cmd[@]}" >>"$LOGFILE" 2>&1 || return $?
}

# Detect package manager and run appropriate installs
if command -v apt >/dev/null 2>&1; then
  echo "Detected apt. Running apt update/install..." | tee -a "$LOGFILE"
  run_elev apt update || true
  run_elev apt install -y python3-gi gir1.2-gtk-3.0 xdg-desktop-portal xdg-desktop-portal-gnome gnome-shell-extension-prefs gnome-shell-extensions gnome-screenshot imagemagick || true
elif command -v dnf >/dev/null 2>&1; then
  echo "Detected dnf. Running dnf install..." | tee -a "$LOGFILE"
  run_elev dnf install -y python3-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot ImageMagick || true
elif command -v pacman >/dev/null 2>&1; then
  echo "Detected pacman. Running pacman -Syu..." | tee -a "$LOGFILE"
  run_elev pacman -Syu --noconfirm python-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot imagemagick || true
else
  echo "No supported package manager detected (apt/dnf/pacman). Exiting." | tee -a "$LOGFILE"
  exit 1
fi

# Optional: restart user services (no systemctl --system changes)
echo "Reloading user services (if applicable)..." | tee -a "$LOGFILE"
# Note: systemd --user may require a running user bus; these commands are best run in user session
run_elev systemctl --user daemon-reload || true
run_elev systemctl --user restart xdg-desktop-portal || true

echo "Done. See log: $LOGFILE" | tee -a "$LOGFILE"

exit 0
