GNOME Material Lab v6

This repository provides a CLI driven toolkit to apply UI tweaks to GNOME Shell via a hybrid approach:
- runtime JS eval (DBus)
- dconf writes for persistent settings
- optional bootloader extension for persistence across sessions

Quick usage:
- `./lab.py apply addons/openbar_ultimate_hybrid.json`  # default is live apply
- `./lab.py apply addons/openbar_ultimate_hybrid.json --dry`  # preview only
- `./lab.py install-boot`  # install bootloader extension (auto-enabled by default)

Notes:
- Many operations touch running GNOME Shell and may require `python3-gi` and the `gnome-extensions` CLI.
- The code will attempt best-effort live actions and persist payloads under `~/.config/tahoe/`.
