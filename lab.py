#!/usr/bin/env python3
"""
GNOME Material Lab v6.3 — Bootloader CLI
Simplified architecture: 3-phase lifecycle
  1. dconf startup → immediately applied via gsettings
  2. Extension enable → CSS/JS cached, extension auto-loads
  3. On login → Everything persists, user sees theme
"""

import sys
import json
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

# === CONSTANTS ===
ROOT = Path(__file__).resolve().parent
ADDONS_DIR = ROOT / "addons"
CONFIG_DIR = Path.home() / ".config/tahoe"
EXT_DIR = Path.home() / ".local/share/gnome-shell/extensions"
BOOT_UUID = "tahoe-boot@material-lab"
EXT_PATH = EXT_DIR / BOOT_UUID
BOOT_JS = CONFIG_DIR / "boot.js"
LIVE_CSS = CONFIG_DIR / "live.css"
MANIFEST = ADDONS_DIR / "_manifest.json"
LOG_DIR = Path.home() / ".local/share/do_root_logs"


def log(msg, icon="•"):
    """Simple logging"""
    print(f"{icon} {msg}")


def log_file(msg):
    """Log to file"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(LOG_DIR / "lab.log", "a") as f:
        f.write(f"[{datetime.now()}] {msg}\n")


def load_addon(addon_file):
    """Load addon JSON"""
    try:
        return json.loads(Path(addon_file).read_text())
    except json.JSONDecodeError as e:
        log(f"❌ Invalid JSON in {addon_file}: {e}", "❌")
        return None
    except FileNotFoundError:
        log(f"❌ Addon not found: {addon_file}", "❌")
        return None


def validate_addon(addon):
    """Check addon structure"""
    required = ["id", "type", "name", "applies_on"]
    for field in required:
        if field not in addon:
            log(f"⚠️  Addon missing '{field}' field", "⚠️")
            return False
    return True


def apply_dconf(addon):
    """Phase 1: Apply dconf settings (immediate, survives logout/login)"""
    if "dconf" not in addon:
        return

    for schema, settings in addon["dconf"].items():
        for key, val in settings.items():
            # Format value
            if isinstance(val, bool):
                val_str = str(val).lower()
            elif isinstance(val, str) and not (val.startswith("[") or val.startswith("'")):
                val_str = f"'{val}'"
            else:
                val_str = str(val)

            try:
                subprocess.run(
                    ["gsettings", "set", schema, key, val_str],
                    check=True,
                    capture_output=True,
                    timeout=5
                )
                log(f"✓ dconf: {schema}/{key} = {val_str}", "⚙️")
            except subprocess.CalledProcessError as e:
                log(f"❌ dconf failed: {schema}/{key}", "❌")
                log_file(f"dconf error: {schema}/{key} - {e}")


def cache_css(addon):
    """Phase 2: Cache CSS to live.css (loaded by extension on enable)"""
    if "css" not in addon:
        return

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    css_content = f"/* {addon.get('name', 'addon')} */\n{addon['css']}\n"

    try:
        with open(LIVE_CSS, "a") as f:
            f.write(css_content)
        log(f"✓ Cached CSS from {addon['id']}", "🎨")
    except IOError as e:
        log(f"❌ CSS cache failed: {e}", "❌")
        log_file(f"css cache error: {e}")


def cache_js(addon):
    """Phase 2: Cache JS to boot.js (executed by extension on enable)"""
    if "js" not in addon:
        return

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    js_content = f"// {addon.get('name', 'addon')}\n{addon['js']}\n"

    try:
        boot_path = CONFIG_DIR / "boot.js"
        with open(boot_path, "a") as f:
            f.write(js_content)
        log(f"✓ Cached JS from {addon['id']}", "⚡")
    except IOError as e:
        log(f"❌ JS cache failed: {e}", "❌")
        log_file(f"js cache error: {e}")


def install_bootloader():
    """Phase 2: Install ESM extension (auto-enables on login)"""
    log("Installing bootloader extension...", "💾")

    if EXT_PATH.exists():
        shutil.rmtree(EXT_PATH)
    EXT_PATH.mkdir(parents=True, exist_ok=True)

    # metadata.json
    metadata = {
        "name": "Tahoe Bootloader",
        "description": "Material Lab Theme Engine",
        "uuid": BOOT_UUID,
        "shell-version": ["45", "46", "47", "48", "49", "50"],
        "version": 20251218
    }
    (EXT_PATH / "metadata.json").write_text(json.dumps(metadata, indent=2))

    # extension.js — ESM with proper boot.js loader
    extension_js = '''import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class TahoeBootExtension extends Extension {
    enable() {
        try {
            const bootPath = GLib.get_home_dir() + '/.config/tahoe/boot.js';
            const file = Gio.File.new_for_path(bootPath);
            
            if (!file.query_exists(null)) {
                console.log('[Tahoe] No boot.js, skipping');
                return;
            }
            
            // Load boot.js content
            const [ok, bytes] = file.load_contents(null);
            if (!ok) {
                console.error('[Tahoe] Failed to load boot.js');
                return;
            }
            
            const decoder = new TextDecoder();
            const code = decoder.decode(bytes);
            
            // Execute boot payload with 300ms delay (let theme context initialize)
            GLib.timeout_add(GLib.PRIORITY_DEFAULT, 300, () => {
                try {
                    const fn = new Function(code);
                    fn();
                    console.log('[Tahoe] Bootloader ready');
                } catch(e) {
                    console.error('[Tahoe] Boot execution error:', e);
                }
                return GLib.SOURCE_REMOVE;
            });
            
        } catch(e) {
            console.error('[Tahoe] Extension error:', e);
        }
    }
    
    disable() {
        // Clean disconnect
    }
}
'''
    (EXT_PATH / "extension.js").write_text(extension_js)
    log(f"✓ Extension installed at {EXT_PATH}", "✓")

    # Enable extension
    try:
        subprocess.run(
            ["gdbus", "call", "--session",
             "--dest", "org.gnome.Shell",
             "--object-path", "/org/gnome/Shell",
             "--method", "org.gnome.Shell.Extensions.Enable",
             f'"{BOOT_UUID}"'],
            capture_output=True,
            timeout=3,
            check=False
        )
        log("✓ Extension enabled", "✓")
    except Exception as e:
        log(f"⚠️  Extension enable warning (may need to reload shell): {e}", "⚠️")


def clear_caches():
    """Clear CSS/JS caches before re-applying"""
    if LIVE_CSS.exists():
        LIVE_CSS.unlink()
    boot_path = CONFIG_DIR / "boot.js"
    if boot_path.exists():
        boot_path.unlink()
    log("Cleared caches", "🗑️")


def check_conflicts(addons):
    """Validate addon compatibility"""
    try:
        manifest = json.loads(MANIFEST.read_text())
    except:
        return True  # No manifest, skip validation

    addon_ids = [a.get("id") for a in addons if a]
    conflicts = manifest.get("conflict_matrix", {})

    for addon_id in addon_ids:
        for conflict_id in conflicts.get(addon_id, []):
            if conflict_id in addon_ids:
                log(f"⚠️  CONFLICT DETECTED: {addon_id} conflicts with {conflict_id}", "⚠️")
                log("    Applying both may cause unexpected behavior", "⚠️")

    return True


def apply_addons(*addon_files, clear=True):
    """Main apply function: all 3 phases at once"""
    if not addon_files:
        log("No addons specified", "⚠️")
        return

    addons = []
    for addon_file in addon_files:
        addon = load_addon(addon_file)
        if addon and validate_addon(addon):
            addons.append(addon)
            log(f"Loaded: {addon.get('name', addon_file)}", "📦")

    if not addons:
        log("❌ No valid addons to apply", "❌")
        return

    # Check conflicts before applying
    check_conflicts(addons)

    # Clear old caches if requested
    if clear:
        clear_caches()

    # Phase 1: Apply dconf settings (immediate)
    log("Phase 1: Applying dconf settings...", "⚙️")
    for addon in addons:
        apply_dconf(addon)

    # Phase 2: Cache CSS/JS + install extension
    log("Phase 2: Caching CSS/JS and installing bootloader...", "💾")
    for addon in addons:
        cache_css(addon)
        cache_js(addon)

    install_bootloader()

    # Done
    log("✅ All addons applied! Changes persist on next login.", "✅")
    log_file(f"Applied {len(addons)} addons: {', '.join([a.get('id') for a in addons])}")


def list_addons():
    """List available addons"""
    addons = sorted([f for f in ADDONS_DIR.glob("*.json") if f.name != "_manifest.json"])
    log(f"Available addons ({len(addons)}):", "📋")
    for addon_file in addons:
        addon = load_addon(str(addon_file))
        if addon:
            print(f"  {addon.get('id', '?'):30} — {addon.get('name', '?')}")


def show_manifest():
    """Display recommended stacks from manifest"""
    try:
        manifest = json.loads(MANIFEST.read_text())
    except:
        log("❌ Manifest not found", "❌")
        return

    log("Recommended addon stacks:", "📚")
    for stack in manifest.get("recommended_stacks", []):
        print(f"\n  {stack['name']}")
        print(f"    {stack['description']}")
        print(f"    addons: {', '.join(stack['addons'])}")


def main():
    """CLI interface"""
    import argparse

    parser = argparse.ArgumentParser(
        description="GNOME Material Lab v6.3 — Apply theme addons",
        prog="./lab.py"
    )

    parser.add_argument(
        "command",
        choices=["apply", "install-boot", "list", "stacks"],
        help="Command to run"
    )

    parser.add_argument(
        "addons",
        nargs="*",
        help="Addon JSON files to apply (for 'apply' command)"
    )

    parser.add_argument(
        "--clear",
        action="store_true",
        default=True,
        help="Clear CSS/JS caches before applying (default: True)"
    )

    parser.add_argument(
        "--no-clear",
        action="store_true",
        help="Append to existing caches instead of clearing"
    )

    args = parser.parse_args()

    if args.command == "apply":
        if not args.addons:
            log("❌ Specify addon files to apply", "❌")
            sys.exit(1)
        apply_addons(*args.addons, clear=not args.no_clear)

    elif args.command == "install-boot":
        log("Installing bootloader only (no addons)...", "💾")
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        install_bootloader()

    elif args.command == "list":
        list_addons()

    elif args.command == "stacks":
        show_manifest()

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
