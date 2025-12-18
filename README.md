# 🎨 GNOME Material Lab v6

> **High-performance UI toolkit for GNOME Shell 45+ — Apply, persist, and iterate on system themes with surgical precision.**

[![GitHub](https://img.shields.io/badge/GitHub-toxicwind%2Fgnome--material--lab--v6-informational?style=flat-square&logo=github)](https://github.com/toxicwind/gnome-material-lab-v6)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)](https://www.python.org/)
[![GNOME Shell 45+](https://img.shields.io/badge/GNOME%20Shell-45+-darkred?style=flat-square)](https://gitlab.gnome.org/GNOME/gnome-shell)

---

## ✨ Features

- **🚀 Live Configuration**: Apply dconf settings, CSS, and JS payloads in real-time
- **💾 Persistent Bootloader**: Auto-load themes across shell restarts via ESM extension
- **🎯 Modular Addons**: 17+ standalone JSON packs — mix-and-match geometry, colors, CSS, JS
- **🌐 Wayland-Ready**: Proper screenshot fallback (DBus → grim), Wayland-native support
- **⚡ Hybrid Architecture**: dconf + DBus Eval + Extension persistence
- **📊 Tracing & Permissions**: Auto-fix root-owned files with sysdig integration
- **🔧 Non-Destructive**: Dry-run mode, rollback support, comprehensive error handling

---

## 🎬 Quick Start

### Prerequisites

```bash
# Install system dependencies
sudo ./scripts/install_system_deps.sh

# Or manually (Fedora/RHEL):
sudo dnf install -y python3-gobject gtk3 xdg-desktop-portal xdg-desktop-portal-gnome \
  gnome-extensions gnome-screenshot grim slurp ImageMagick
```

### Basic Usage

```bash
# Install bootloader extension (enables persistence)
./lab.py install-boot

# Apply a standalone addon
./lab.py apply --yolo addons/openbar_geometry.json

# Preview changes (dry-run)
./lab.py apply addons/openbar_material_surface.json --dry

# Unlock unsafe-mode for full JS eval
./lab.py unlock

# Eval arbitrary JS into running shell
./lab.py eval "Main.notify('Hello', 'GNOME Material Lab')" --save
```

### Using `do_root` for Privileged Operations

```bash
# Run with automatic sudo + sysdig tracing + permission fixing
bash do_root ./lab.py apply --yolo addons/openbar_diamond_bezel.json

# Logs saved to: ~/.local/share/do_root_logs/
```

---

## 📦 Available Addons

### OpenBar Baseline (Mix-and-Match)
- `openbar_geometry.json` — Height, vertical padding, margin
- `openbar_material_surface.json` — Gradient, colors, alpha
- `openbar_diamond_bezel.json` — Border style, width, color
- `openbar_runtime_js.json` — JS class + notification
- `openbar_css_live.json` — Live CSS polish

### OpenBar Tweaked Variants
- `openbar_geometry_tweaked.json` — Larger bar (42px height)
- `openbar_material_surface_tweaked.json` — Horizontal gradient, adjusted colors
- `openbar_diamond_bezel_tweaked.json` — Subtle borders, rounded corners + shadow
- `openbar_css_live_tweaked.json` — Backdrop blur, transitions, hover effects
- `openbar_runtime_js_tweaked.json` — Enhanced JS + notifications

### Premium Themes
- `openbar_ultimate_hybrid.json` — Full package (geometry + material + bezel + CSS + JS)
- `openbar_ultimate_hybrid_tweaked.json` — Tweaked full package

### CSS Enhancements
- `css_comprehensive_rounding.json` — Border-radius 12px panel, 8px buttons, fixed red edges
- `design_refined_openbar.json` — Subtle refinements, low-contrast polish
- `design_muted_cyan.json` — Restrained cyan accent, minimal borders
- `design_dark_glass.json` — Translucent glassy header, soft shadow

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GNOME Material Lab v6                      │
├─────────────────────────────────────────────────────────────┤
│ lab.py (CLI Engine)                                           │
│ ├─ install-boot      → Deploy tahoe-boot@material-lab ESM ext │
│ ├─ apply <pack>      → Load dconf + JS + CSS from JSON addon  │
│ ├─ eval <script>     → Live JS injection via DBus Eval        │
│ ├─ css <style>       → Live CSS injection + persist           │
│ └─ unlock            → Enable gsettings unsafe-mode           │
├─────────────────────────────────────────────────────────────┤
│ Bootloader Extension (tahoe-boot@material-lab)               │
│ ├─ Read ~/.config/tahoe/boot.js at shell startup              │
│ ├─ Execute persisted JS payloads                             │
│ └─ Load ~/.config/tahoe/live.css on demand                   │
├─────────────────────────────────────────────────────────────┤
│ Persistence Layer                                             │
│ ├─ dconf writes (gsettings)                                   │
│ ├─ ~/.config/tahoe/boot.js (persisted JS)                     │
│ └─ ~/.config/tahoe/live.css (persisted styles)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuration

### Addon JSON Schema

```json
{
  "pack_id": "unique_id",
  "pack_name": "Display Name",
  "description": "What this pack does",
  "defaults": {
    "reload_extensions": ["extension@uuid"]
  },
  "steps": [
    {
      "name": "Step 1: Description",
      "type": "dconf_dir",
      "apply": [
        "dconf write /path/to/key value"
      ]
    },
    {
      "name": "Step 2: JS Code",
      "type": "js_eval",
      "js_payload": "Main.panel.add_style_class_name('custom');"
    },
    {
      "name": "Step 3: CSS",
      "type": "css_live",
      "css": "#panel { border-radius: 12px; }"
    }
  ]
}
```

---

## 📊 System Integration

### Bootloader Extension (ESM Module)
Located at `~/.local/share/gnome-shell/extensions/tahoe-boot@material-lab/`:
- **extension.js** — ESM-compliant extension class
- **metadata.json** — GNOME Shell 45-50 compatibility
- Runs at shell startup, loads persisted payloads

### Persistence Paths
- `~/.config/tahoe/boot.js` — JS payloads (executed by bootloader)
- `~/.config/tahoe/live.css` — CSS rules (injected live + loaded by bootloader)

### DBus Integration
- `org.gnome.Shell` / `Eval` method — Live JS injection into shell process
- Fallback: Save to `boot.js` if DBus eval fails
- Wayland-safe: Proper error handling for restricted compositors

---

## 🚀 Advanced Usage

### Apply Multiple Addons in Sequence

```bash
./lab.py apply --yolo addons/openbar_geometry.json && \
./lab.py apply --yolo addons/openbar_material_surface.json && \
./lab.py apply --yolo addons/openbar_diamond_bezel.json && \
./lab.py apply --yolo addons/css_comprehensive_rounding.json
```

### Create Custom Addon

```json
{
  "pack_id": "my_theme",
  "pack_name": "My Custom Theme",
  "description": "Personal configuration",
  "steps": [
    {
      "name": "Set panel height",
      "type": "dconf_dir",
      "apply": ["dconf write /org/gnome/shell/extensions/openbar/height 40.0"]
    },
    {
      "name": "Add custom CSS",
      "type": "css_live",
      "css": "#panel { background: rgba(20,20,20,0.95); }"
    }
  ]
}
```

Save to `addons/my_theme.json` and apply:
```bash
./lab.py apply --yolo addons/my_theme.json
```

### Dry-Run (Preview Mode)

```bash
./lab.py apply addons/openbar_ultimate_hybrid.json --dry
```

Shows all actions that will be taken **without applying them**.

---

## 🐛 Troubleshooting

### Extension Not Loading
```bash
# Check if extension is visible to GNOME Shell
gnome-extensions list --enabled | grep tahoe

# Manually enable
gnome-extensions enable tahoe-boot@material-lab

# Check shell logs
journalctl -u gnome-session-manager -f
```

### CSS Not Applying
- Logout/login to reload shell and CSS
- Or: Disable and re-enable the extension
- Check `~/.config/tahoe/live.css` exists and is non-empty

### DBus Eval Fails
- Enable unsafe-mode: `./lab.py unlock`
- Or: Check shell version is 45+
- DBus errors are logged; payloads fall back to boot.js persistence

### Screenshot Fallback Issues
- grim requires Wayland compositor support (some compositors don't expose it)
- This is non-blocking; styling still applies
- Use `grim` manually if needed: `grim ~/screenshot.png`

---

## 📁 Project Structure

```
gnome-material-lab-v6/
├── lab.py                          # Main CLI engine
├── do_root                         # Sudo helper with sysdig tracing
├── scripts/
│   ├── install_system_deps.sh      # Dependency installer
│   ├── apply_system_changes.sh     # System integration
│   └── run_install_with_pkexec.sh  # Privileged runner
├── addons/                         # 17+ JSON theme packs
│   ├── openbar_*.json
│   ├── css_comprehensive_rounding.json
│   └── design_*.json
├── boot/
│   └── boot.js                     # Bootloader template
├── packs/                          # Preset full packages
├── templates/
│   ├── payload.js
│   └── style.css
├── library/                        # Shared code (future)
├── snapshots/                      # Auto-generated screenshots
├── logs/                           # Execution logs
├── lab_state/                      # State tracking
└── README.md
```

---

## 📝 Logging & Debugging

### CLI Logs
All operations logged with timestamps and status:
```bash
cat ~/.local/share/do_root_logs/YYYYMMDD_HHMMSS.log
```

### Shell Journal
Monitor GNOME Shell for bootloader execution:
```bash
journalctl -u gnome-shell -f
```

### Persistent State
Check what was applied:
```bash
cat ~/.config/tahoe/boot.js
cat ~/.config/tahoe/live.css
gsettings get org.gnome.shell.extensions.openbar height
```

---

## 🔐 Security Notes

- **Credentials**: `do_root` script contains hardcoded pass (local use only)
- **DBus Eval**: Requires `disable-extension-version-validation` (unsafe-mode)
- **Sysdig**: Requires CAP_SYS_RESOURCE; auto-fixes file ownership post-execution
- **Persistence**: All payloads stored in user home; no system-wide changes

---

## 🤝 Contributing

Contributions welcome! To add new themes:

1. Create a new `addons/my_theme.json` file
2. Test with `./lab.py apply --yolo addons/my_theme.json --dry`
3. Apply and verify visually
4. Open a PR with description of theme

---

## 📄 License

MIT License — See [LICENSE](LICENSE) for details.

---

## 🙌 Acknowledgments

- GNOME Shell contributors & extension ecosystem
- Material Design 3 for color & rounding principles
- Wayland pioneers for robust security model

---

## 📞 Support

- **Issues**: Open a GitHub issue with reproduction steps
- **Discussions**: Use GitHub Discussions for ideas & questions
- **Shell Version**: Tested on GNOME 45, 46, 47, 48, 49, 50
- **Wayland/X11**: Both supported; Wayland recommended

---

<div align="center">

**Made with ❤️ for GNOME Shell enthusiasts**

*Press ⭐ if you find this useful!*

</div>
