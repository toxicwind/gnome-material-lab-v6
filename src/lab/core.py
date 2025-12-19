#!/usr/bin/env python3
"""
GNOME MATERIAL LAB v6.4 — SINGULARITY ENGINE
- Native Portal Screenshot (Wayland Fix)
- ESM Bootloader Bridge (GNOME 45+ Fix)
- Blueprints/Addons Unified Architecture
- JSON-First Logging
"""
import sys, json, subprocess, shutil, os, argparse, time, glob
from pathlib import Path
from datetime import datetime

# ============================================================================
# 1. CONFIGURATION
# ============================================================================
ROOT = Path(__file__).resolve().parent.parent.parent
# Unified Architecture: All JSONs live in 'blueprints'
ADDONS_DIRS = [ROOT / "blueprints"]
BOOT_CONFIG_DIR = Path.home() / ".config/tahoe"
BOOT_JS_PATH = BOOT_CONFIG_DIR / "boot.js"
LIVE_CSS = BOOT_CONFIG_DIR / "live.css"
STATUS_LOG = BOOT_CONFIG_DIR / "status.log"
EXT_DIR = Path.home() / ".local/share/gnome-shell/extensions"
BOOT_UUID = "tahoe-boot@material-lab"

def log(msg, icon="•"): print(f"{icon} {msg}")

def ensure_deps():
    """Ensure python dbus/gobject are installed (System Level)"""
    try:
        import dbus
        from gi.repository import GLib
    except ImportError:
        log("Missing python-dbus/gobject. Installing...", "🔧")
        # Call llm_command_helper to install system deps (best-effort)
        subprocess.run(["./llm_command_helper", "dnf", "install", "-y", "python3-dbus", "python3-gobject"], check=False)
        subprocess.run(["./llm_command_helper", "apt", "install", "-y", "python3-dbus", "python3-gi"], check=False)

# ============================================================================
# 2. SCREENSHOTS (WAYLAND NATIVE)
# ============================================================================
def take_portal_screenshot():
    """Takes a screenshot using the XDG Desktop Portal (Wayland safe)"""
    ensure_deps()
    try:
        import dbus, dbus.mainloop.glib
        from gi.repository import GLib
    except ImportError:
        log("Screenshot deps failed to load.", "❌")
        return

    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    target = ROOT / "snapshots" / f"ghost_{ts}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    
    log("📸 Requesting Portal Screenshot...", "👻")

    def handler(response, result):
        if response == 0 and "uri" in result:
            uri = result["uri"].replace("file://", "")
            try:
                # Copy from portal cache to our snapshots dir
                shutil.copy(uri, target)
                os.chmod(target, 0o644)
                log(f"Saved: {target.name}", "✅")
            except Exception as e: log(f"Copy failed: {e}", "❌")
        else:
            log(f"Portal denied request: {response}", "⚠️")
        loop.quit()

    try:
        dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
        bus = dbus.SessionBus()
        token = f"tahoe_{ts}"
        sender = bus.get_connection().get_unique_name()[1:].replace(".", "_")
        path = f"/org/freedesktop/portal/desktop/request/{sender}/{token}"
        
        bus.add_signal_receiver(handler, dbus_interface="org.freedesktop.portal.Request", path=path)
        
        bus.get_object("org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop") \
           .Screenshot("", {"handle_token": token, "interactive": False}, dbus_interface="org.freedesktop.portal.Screenshot")
        
        loop = GLib.MainLoop()
        # Timeout after 10 seconds to avoid hanging if portal is broken or compositor lag
        def _timeout():
            loop.quit()
            return False
        GLib.timeout_add_seconds(10, _timeout)
        loop.run()
    except Exception as e:
        log(f"DBus Screenshot Error: {e}", "⚠️")

# ============================================================================
# 3. BOOTLOADER (ESM BRIDGE)
# ============================================================================
def install_bootloader():
    """Installs the GNOME 45+ Compatible Extension"""
    log("Installing Bootloader (User Mode)...", "💾")
    ext_path = EXT_DIR / BOOT_UUID
    if ext_path.exists(): shutil.rmtree(ext_path)
    ext_path.mkdir(parents=True, exist_ok=True)
    
    # Metadata for GNOME 45-50
    (ext_path / "metadata.json").write_text(json.dumps({
        "name": "Tahoe Bootloader", "description": "Material Lab Persistence",
        "uuid": BOOT_UUID, "shell-version": ["45","46","47","48","49","50"], "version": 2025
    }, indent=2))
    
    # ESM Bridge: Injects 'Main' into the payload scope
    (ext_path / "extension.js").write_text("""
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class TahoeBoot extends Extension {
    enable() {
        try {
            const p = GLib.get_home_dir() + '/.config/tahoe/boot.js';
            const f = Gio.File.new_for_path(p);
            const [, bytes] = f.load_contents(null);
            const js = (typeof TextDecoder !== 'undefined')
                ? new TextDecoder('utf-8').decode(bytes)
                : imports.byteArray.toString(bytes);

            new Function('Main', js)(Main);
            console.log('[Tahoe] boot.js executed');
        } catch (e) {
            console.error('[Tahoe] Error executing boot.js:', e);
        }
    }
    disable() {}
}
""")
    
    # Enable extension
    try:
        subprocess.run(["gnome-extensions", "enable", BOOT_UUID], check=False)
        log("Bootloader Active", "✓")
    except FileNotFoundError:
        log("gnome-extensions CLI not found (skipping enable)", "⚠️")
    
    # Initialize config dir
    BOOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not BOOT_JS_PATH.exists():
        BOOT_JS_PATH.write_text("// Boot Payload\n(function(Main){ log('[Tahoe] Init'); })(Main);")
    
    take_portal_screenshot()

# ============================================================================
# 4. GHOST LAB (NESTED SHELL)
# ============================================================================
def ghost_run():
    """Starts a nested Wayland GNOME Shell"""
    log("👻 STARTING GHOST LAB...", "🔮")
    subprocess.run(["dbus-run-session", "--", "gnome-shell", "--nested", "--wayland"], check=False)

def ghost_peek():
    """Starts nested shell, waits 5s, screenshots, kills it"""
    log("👻 STARTING GHOST PEEK...", "📸")
    
    # 1. Start background process
    proc = subprocess.Popen(
        ["dbus-run-session", "--", "gnome-shell", "--nested", "--wayland"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    
    try:
        log("   Waiting 5s for render...", "⏳")
        time.sleep(5)
        
        # 2. Screenshot
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        out_path = ROOT / f"ghost_peek_{ts}.png"
        
        # Try gnome-screenshot or grim
        if shutil.which("gnome-screenshot"):
            subprocess.run(["gnome-screenshot", "-f", str(out_path)], check=False)
        elif shutil.which("grim"):
            subprocess.run(["grim", str(out_path)], check=False)
        else:
            log("No screenshot tool found.", "❌")
            
        if out_path.exists():
            log(f"Snapshot saved: {out_path.name}", "✅")
            subprocess.run(["xdg-open", str(out_path)], check=False)
            
    finally:
        # 3. Kill
        proc.terminate()
        try: proc.wait(timeout=2)
        except: proc.kill()
        log("Ghost Shell Terminated.", "💀")

# ============================================================================
# 4. BLUEPRINT APPLICATION
# ============================================================================
def load_blueprint(name):
    # Try exact path
    p = Path(name)
    if p.exists(): return json.loads(p.read_text())
    
    # Try searching in blueprint dirs (Flat)
    for d in ADDONS_DIRS:
        if not d.exists(): continue
        
        # 1. Direct path relative to ROOT/blueprints
        p = d / name
        if p.exists(): return json.loads(p.read_text())
        
        # 2. Try with .json suffix
        p = d / f"{name}.json"
        if p.exists(): return json.loads(p.read_text())

    log(f"Blueprint not found: {name}", "❌")
    return None

def validate_blueprints(names):
    """Checks a list of blueprints and returns only valid ones"""
    valid = []
    for name in names:
        if load_blueprint(name):
            valid.append(name)
        else:
            log(f"Warning: Atom '{name}' not found.", "⚠️")
    return valid

def check_conflicts(names):
    """Scan blueprints for overlapping DConf keys"""
    print(f"\n🔍 Conflict Analysis: {', '.join(names)}")
    
    coverage = {} # key -> list of blueprints defining it
    
    for name in names:
        data = load_blueprint(name)
        if not data or "dconf" not in data: continue
        
        for schema, keys in data["dconf"].items():
            for key in keys:
                full_key = f"{schema}/{key}"
                if full_key not in coverage: coverage[full_key] = []
                coverage[full_key].append(name)
    
    collisions = {k: v for k, v in coverage.items() if len(v) > 1}
    
    if collisions:
        print("\n⚠️  CONFLICTS DETECTED:")
        for k, v in collisions.items():
            print(f"  - {k} defined in: {', '.join(v)}")
        return False
    else:
        print("\n✅ No conflicts detected.")
        return True

def apply(names, clear=True):
    settings = {}
    
    # 1. Load Blueprints
    for name in names:
        data = load_blueprint(name)
        if data:
            log(f"Loaded: {data.get('name', name)}", "📦")
            settings.update(data)

    if not settings: return log("No valid blueprints loaded.", "❌")

    # 2. Apply dconf (User Context)
    if "dconf" in settings:
        log("Applying dconf settings...", "⚙️")
        for s, k in settings["dconf"].items():
            for key, val in k.items():
                v = f"'{val}'" if isinstance(val, str) else str(val).lower() if isinstance(val, bool) else str(val)
                subprocess.run(["gsettings", "set", s, key, v], check=False)

    # 3. Persist CSS/JS
    BOOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    if "css" in settings:
        mode = "w" if clear else "a"
        with open(LIVE_CSS, mode) as f: f.write(settings["css"] + "\n")
        log(f"CSS Updated ({len(settings['css'])} bytes)", "🎨")

    if "js" in settings:
        mode = "w" if clear else "a"
        js_payload = f"// Payload\n(function(Main){{ {settings['js']} }})(Main);\n"
        with open(BOOT_JS_PATH, mode) as f: f.write(js_payload)
        log("JS Payload Updated", "⚡")

    # 4. Status Log
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "event": "apply",
        "blueprints": names
    }
    with open(STATUS_LOG, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

# ============================================================================
# 5. CLI INTERFACE
# ============================================================================
def list_addons():
    log("Atomic Catalog:", "📋")
    for d in ADDONS_DIRS:
        if d.exists():
            for f in sorted(d.glob("*.json")):
                if f.name.startswith("_"): continue
                try:
                    data = json.loads(f.read_text())
                    print(f"  {f.stem:<40} — {data.get('name', 'Unknown')}")
                except: pass

def main():
    # Refuse to run as root. lab.py must be run as the unprivileged user so
    # $HOME, gsettings, and the portal session are correct. llm_command_helper is the
    # privileged helper that should be used to perform privileged actions.
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        log("Refusing to run as root. Run as 'toxic' so $HOME, portal, and gsettings are correct.", "❌")
        sys.exit(2)

    parser = argparse.ArgumentParser(description="GNOME Material Lab v6.4")
    subparsers = parser.add_subparsers(dest="cmd")
    
    subparsers.add_parser("install-boot")
    subparsers.add_parser("list")
    subparsers.add_parser("ghost")
    subparsers.add_parser("peek")
    
    p_apply = subparsers.add_parser("apply")
    p_apply.add_argument("blueprints", nargs="+")
    p_apply.add_argument("--no-clear", action="store_true", help="Append instead of overwrite")
    
    p_check = subparsers.add_parser("check")
    p_check.add_argument("blueprints", nargs="+")
    
    args = parser.parse_args()
    
    if args.cmd == "install-boot": install_bootloader()
    elif args.cmd == "list": list_addons()
    elif args.cmd == "apply": apply(args.blueprints, clear=not args.no_clear)
    elif args.cmd == "check": check_conflicts(args.blueprints)
    elif args.cmd == "ghost": ghost_run()
    elif args.cmd == "peek": ghost_peek()
    else: parser.print_help()

if __name__ == "__main__":
    main()
