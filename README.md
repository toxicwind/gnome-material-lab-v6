# 🎨 GNOME Material Lab v6.3

> **Modern GNOME Shell theming engine with modular, composable addons**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GNOME: 45-50](https://img.shields.io/badge/GNOME-45--50-blue.svg)](https://www.gnome.org)
[![Python: 3.8+](https://img.shields.io/badge/Python-3.8+-green.svg)](https://python.org)
[![GitHub: toxicwind/gnome-material-lab-v6](https://img.shields.io/badge/GitHub-Private%20Repo-lightgrey.svg)](https://github.com/toxicwind/gnome-material-lab-v6)

---

## ✨ What It Does

Material Lab applies **modular, mix-and-match theme addons** to GNOME Shell. Choose from 15+ standalone JSON addons to:

- 🎯 **Customize geometry** (height, padding, margins)
- 🎨 **Pick a surface aesthetic** (colors, gradients, opacity)
- 🔲 **Configure borders** (style, color, radius, shadow)
- 🖼️ **Select CSS themes** (flat, glass, neon, refined)
- ⚡ **Run custom JS** on bootloader enable
- 🧩 **Compose your own stacks** (no conflicts, full transparency)

Everything **persists across logout/login** via a bootloader extension + dconf.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
sudo ./scripts/install_system_deps.sh
```

### 2. Install Bootloader
```bash
python3 lab.py install-boot
```

### 3. Apply a Recommended Stack
```bash
# OpenBar Premium (large geometry + modern theme)
python3 lab.py apply \
  addons/geometry.large.json \
  addons/surface.horizontal_cool.json \
  addons/bezel.subtle.json \
  addons/theme.bold_cyan.json \
  addons/runtime.core_init.json
```

### 4. Logout & Log Back In
Changes persist automatically! ✅

---

## 📋 Available Addons

### **Geometry** (choose one)
- `geometry.standard` — 38px height, 2px padding, 0px margin
- `geometry.large` — 42px height, 4px padding, 2px margin _(tweaked, spacious)_

### **Surface** (choose one)
- `surface.vertical_neutral` — Neutral dark grays, vertical gradient
- `surface.horizontal_cool` — Cool blues, horizontal gradient _(tweaked)_
- `surface.neon` — Deep blacks, vibrant color accents

### **Bezel/Border** (choose one)
- `bezel.minimal` — 2px solid white border, sharp corners
- `bezel.subtle` — 1px light gray, rounded corners, soft shadow _(tweaked)_
- `bezel.neon` — Hot pink/magenta, vibrant shadow

### **CSS Themes** (choose one)
- `theme.flat_neutral` — Minimal flat design, low-contrast
- `theme.bold_cyan` — Modern, blur effect, smooth transitions _(tweaked)_
- `theme.glassmorphism` — Frosted glass, 12px blur, soft shadow
- `theme.neon_pink_cyan` — Vibrant neon with glowing effects
- `theme.refined` — Subtle, elegant minimalism

### **Runtime/JS** (optional, can stack)
- `runtime.core_init` — Marks panel as 'tahoe-active', sends startup notification

### **Utilities** (safe to stack with everything)
- `css_comprehensive_rounding` — 12px panel radius, 8px buttons, fixes red edges

---

## 🎯 Recommended Stacks

### OpenBar Standard
Baseline, elegant configuration:
```bash
python3 lab.py apply \
  addons/geometry.standard.json \
  addons/surface.vertical_neutral.json \
  addons/bezel.minimal.json \
  addons/theme.flat_neutral.json \
  addons/runtime.core_init.json
```

### OpenBar Premium
Enhanced, modern configuration:
```bash
python3 lab.py apply \
  addons/geometry.large.json \
  addons/surface.horizontal_cool.json \
  addons/bezel.subtle.json \
  addons/theme.bold_cyan.json \
  addons/runtime.core_init.json
```

### Neon Vibes
Vibrant, energetic aesthetic:
```bash
python3 lab.py apply \
  addons/geometry.large.json \
  addons/surface.neon.json \
  addons/bezel.neon.json \
  addons/theme.neon_pink_cyan.json \
  addons/runtime.core_init.json
```

### Glassmorphism Minimal
Modern glass effect:
```bash
python3 lab.py apply \
  addons/geometry.standard.json \
  addons/surface.vertical_neutral.json \
  addons/bezel.minimal.json \
  addons/theme.glassmorphism.json \
  addons/runtime.core_init.json
```

### Premium + Rounding
Premium stack + comprehensive rounding addon:
```bash
python3 lab.py apply \
  addons/geometry.large.json \
  addons/surface.horizontal_cool.json \
  addons/bezel.subtle.json \
  addons/theme.bold_cyan.json \
  addons/runtime.core_init.json \
  addons/css_comprehensive_rounding.json
```

---

## 🛠️ CLI Commands

### List Available Addons
```bash
python3 lab.py list
```

### Show Recommended Stacks
```bash
python3 lab.py stacks
```

### Apply Addons (with clear caches)
```bash
python3 lab.py apply addons/geometry.large.json addons/theme.bold_cyan.json
```

### Append Addons (don't clear existing CSS/JS)
```bash
python3 lab.py apply addons/css_comprehensive_rounding.json --no-clear
```

### Install Bootloader Only
```bash
python3 lab.py install-boot
```

---

## 🏗️ Architecture

### 3-Phase Lifecycle

#### Phase 1: **dconf Startup** (immediate)
- Geometry, surface, bezel settings applied via `gsettings set`
- Survives logout/login automatically
- No extension reload needed

#### Phase 2: **Extension Enable** (on login)
- Bootloader extension (`tahoe-boot@material-lab`) auto-enables
- CSS cached to `~/.config/tahoe/live.css`
- JS cached to `~/.config/tahoe/boot.js`

#### Phase 3: **Boot Payload Execution** (300ms delay)
- Extension loads `boot.js` with 300ms delay (lets theme context initialize)
- CSS loaded via `St.ThemeContext`
- JS executes in proper ESM context
- User sees complete themed shell ✅

### File Structure

```
gnome-material-lab-v6/
├── lab.py                  # Main CLI (600 lines)
├── scripts/
│   ├── install_system_deps.sh
│   ├── apply_system_changes.sh
│   └── run_install_with_pkexec.sh
├── addons/                 # 15 modular JSON addons
│   ├── _manifest.json      # Registry + conflict matrix
│   ├── geometry.*.json     # Geometry variants
│   ├── surface.*.json      # Surface variants
│   ├── bezel.*.json        # Border variants
│   ├── theme.*.json        # CSS themes
│   ├── runtime.*.json      # JS payloads
│   └── css_*.json          # Utility CSS
├── boot/                   # Extension source (auto-generated)
├── templates/              # CSS/JS templates
├── library/                # Utility modules
├── README.md               # This file
└── .gitignore              # Comprehensive exclusions

# Persistence Directories
~/.local/share/gnome-shell/extensions/tahoe-boot@material-lab/
  ├── metadata.json         # GNOME 45-50 compatibility
  └── extension.js          # ESM bootloader
~/.config/tahoe/
  ├── boot.js               # Cached JS payload
  └── live.css              # Cached CSS rules
```

---

## 📊 Addon Metadata Schema

Each addon JSON declares:

```json
{
  "id": "geometry.large",
  "type": "dconf",
  "name": "Geometry — Large",
  "description": "...",
  "applies_on": "startup",
  "version": "1.0",
  
  "conflicts_with": ["geometry.standard", "geometry.compact"],
  "requires": ["openbar@neuromorph"],
  "safe_to_stack_with": ["surface.*", "bezel.*", "theme.*"],
  
  "dconf": {
    "org.gnome.shell.extensions.openbar": {
      "height": "42.0",
      "vpad": "4.0"
    }
  }
}
```

### Metadata Fields

| Field | Type | Purpose |
|-------|------|---------|
| `id` | string | Unique addon identifier |
| `type` | enum | dconf \| css \| js \| hybrid |
| `name` | string | Human-readable name |
| `applies_on` | enum | startup \| extension_enable \| extension_enable_once |
| `conflicts_with` | array | Addon IDs to avoid |
| `requires` | array | Required GNOME extensions |
| `safe_to_stack_with` | array | Compatible addon patterns |
| `dconf` | object | dconf schema → settings |
| `css` | string | CSS rules to inject |
| `js` | string | JavaScript payload |

---

## 🔒 Security & Quality

- **No credentials** in repo (all in `.gitignore`)
- **Full logging** to `~/.local/share/do_root_logs/`
- **GNOME 45-50** support
- **Wayland/X11** compatible
- **Non-destructive** (rollback by deleting `~/.config/tahoe/`)

---

## 🐛 Troubleshooting

### Changes not applying?
```bash
gnome-extensions list | grep tahoe-boot
gnome-extensions disable tahoe-boot@material-lab
gnome-extensions enable tahoe-boot@material-lab
# Logout & login
```

### dconf errors?
- OpenBar extension may not be installed
- Errors don't block CSS/JS application

### Extension won't enable?
```bash
cat ~/.local/share/gnome-shell/extensions/tahoe-boot@material-lab/extension.js
journalctl -f | grep tahoe
```

### CSS not loading?
```bash
cat ~/.config/tahoe/live.css
gsettings get org.gnome.desktop.interface gtk-theme
```

---

## 📜 License

MIT License

---

**Version**: 6.3 | **Updated**: 2025-12-18 | **Status**: Production Ready ✅
