#!/usr/bin/env bash
# Installer helper for system-level dependencies required by GNOME Material Lab
# Usage: sudo ./scripts/install_system_deps.sh
# NOTE: This script must be run by a user with sudo privileges. It will NOT
# read or accept passwords from the repository or from this agent.

set -euo pipefail
shopt -s inherit_errexit

PKGS_APT=(python3-gi gir1.2-gtk-3.0 xdg-desktop-portal xdg-desktop-portal-gnome gnome-shell-extension-prefs gnome-shell-extensions gnome-screenshot grim slurp imagemagick)
PKGS_DNF=(python3-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot grim slurp ImageMagick)
PKGS_PACMAN=(python-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot grim slurp imagemagick)

echo "This script will install system packages required by GNOME Material Lab." 
echo "You must run this with sudo. I will not prompt for or accept any password here."
read -p "Proceed and run package installs now? [y/N] " -r
if [[ "$REPLY" != "y" && "$REPLY" != "Y" ]]; then
  echo "Aborted by user. To install manually, run the package manager commands listed in the script." >&2
  exit 1
fi

if command -v apt >/dev/null 2>&1; then
  echo "Detected apt (Debian/Ubuntu). Updating and installing..."
  apt update
  apt install -y "${PKGS_APT[@]}"
  echo "Done."
  exit 0
fi

if command -v dnf >/dev/null 2>&1; then
  echo "Detected dnf (Fedora). Installing..."
  dnf install -y "${PKGS_DNF[@]}"
  echo "Done."
  exit 0
fi

if command -v pacman >/dev/null 2>&1; then
  echo "Detected pacman (Arch). Installing..."
  pacman -Syu --noconfirm "${PKGS_PACMAN[@]}"
  echo "Done."
  exit 0
fi

# Fallback: show suggested commands
cat <<'EOF'
Could not detect supported package manager (apt, dnf, pacman).
Please install the following packages using your distribution's package manager:

Debian/Ubuntu (apt):
  sudo apt update && sudo apt install -y python3-gi gir1.2-gtk-3.0 xdg-desktop-portal xdg-desktop-portal-gnome gnome-shell-extension-prefs gnome-shell-extensions gnome-screenshot grim slurp imagemagick

Fedora (dnf):
  sudo dnf install -y python3-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot grim slurp ImageMagick

Arch (pacman):
  sudo pacman -Syu python-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome gnome-extensions gnome-screenshot grim slurp imagemagick

Notes:
- `grim` and `slurp` are Wayland-native screen capture tools; they are included above in the sample commands.
- For minimal dev setups you can use micromamba/conda and install `pygobject`, `pycairo`, `gobject-introspection`, `dbus-python` from conda-forge.
EOF

exit 1
