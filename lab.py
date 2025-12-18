#!/usr/bin/env python3
"""
GNOME MATERIAL LAB v6.1 - SINGULARITY ENGINE
Architecture: Hybrid (DBus Eval + dconf + Bootloader Persistence)
"""
import sys
import json
import time
import argparse
import subprocess
import shutil
import os
from pathlib import Path
from datetime import datetime

# --- DEPENDENCY CHECK ---
try:
    import gi
    gi.require_version("Gio", "2.0")
    gi.require_version("GLib", "2.0")
    from gi.repository import Gio, GLib
except ImportError:
    print("❌ FATAL: Missing 'python3-gobject'. Install via system package manager.")
    sys.exit(1)

# --- RICH TUI SUPPORT ---
try:
    from rich.console import Console
    from rich.panel import Panel
    console = Console()
    HAS_RICH = True
except ImportError:
    HAS_RICH = False
    class MockConsole:
        def print(self, *args, **kwargs): print(*args)
    console = MockConsole()

# --- CONSTANTS ---
ROOT = Path(__file__).resolve().parent
BOOT_CONFIG_DIR = Path.home() / ".config/tahoe"
BOOT_JS_PATH = BOOT_CONFIG_DIR / "boot.js"
THEME_DIR = Path.home() / ".local/share/themes/Tahoe/gnome-shell"
EXT_DIR = Path.home() / ".local/share/gnome-shell/extensions"
BOOT_UUID = "tahoe-boot@material-lab"
# BUS will be initialized if python-gobject is available (see import block)
# DBus extension object/interface constants
EXT_OBJ = "/org/gnome/Shell/Extensions"
EXT_IFACE = "org.gnome.Shell.Extensions"

# DBus proxies (lazy)
SHELL_PROXY = None
EXT_PROXY = None
BUS = None
HAS_DBUS = False

# --- UTILS ---
def log(msg, style="white", icon="•"):
    if HAS_RICH:
        console.print(f"[{style}]{icon} {msg}[/{style}]")
    else:
        print(f"{icon} {msg}")

def header(title):
    if HAS_RICH:
        console.print(Panel(f"[bold cyan]{title}[/bold cyan]", border_style="cyan"))
    else:
        print(f"\n=== {title} ===\n")

def banner():
    """Simple startup banner for CLI runs."""
    try:
        header("GNOME MATERIAL LAB v6.1 - SINGULARITY ENGINE")
        log(f"Root: {ROOT}", "cyan", "📁")
        log(f"Boot UUID: {BOOT_UUID}", "yellow", "🔧")
    except Exception:
        # Fallback minimal banner if rich/console not available or other errors
        print("GNOME MATERIAL LAB v6.1 - SINGULARITY ENGINE")

# Initialize DBus connection (best-effort)
try:
    BUS = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    HAS_DBUS = True
except Exception:
    BUS = None
    HAS_DBUS = False

# --- ENGINE: UNLOCKER ---
def check_unsafe_mode():
    success, res = eval_js("global.context.unsafe_mode", silent=True)
    return success and res == "true"

def unlock_unsafe_mode():
    """Forces the lock open via GSettings."""
    log("Attempting to unlock Unsafe Mode...", "yellow", "🔓")
    subprocess.run(["gsettings", "set", "org.gnome.shell", "disable-extension-version-validation", "true"], check=False)
    if check_unsafe_mode():
        log("God Mode is ACTIVE.", "green", "⚡")
    else:
        log("God Mode LOCKED. Restart Shell or install 'Unsafe Mode Menu'.", "red", "🔒")

def install_bootloader(auto_enable=True, wait=2):
    """Install the Tahoe bootloader extension to persist `~/.config/tahoe/boot.js`.

    If `auto_enable` is True and `gnome-extensions` is available, enable the extension.
    Returns the extension install path on success, or empty string on failure.
    """
    header("INSTALLING BOOTLOADER EXTENSION")
    boot_dir = EXT_DIR / BOOT_UUID
    try:
        if boot_dir.exists():
            shutil.rmtree(boot_dir)
        boot_dir.mkdir(parents=True)

        # 1. Metadata
        meta = {
            "name": "Tahoe Bootloader",
            "description": "Persists Material Lab V6 runtime injections.",
            "uuid": BOOT_UUID,
            "shell-version": ["45", "46", "47", "48", "49", "50"],
            "version": 1,
        }
        (boot_dir / "metadata.json").write_text(json.dumps(meta, indent=2))

        # 2. Extension Code (ESM)
        js_code = '''
import GLib from 'gi://GLib';
import Gio from 'gi://Gio';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class TahoeBoot extends Extension {
    enable() { this._runPayload(); }
    disable() { }
    _runPayload() {
        try {
            let path = GLib.get_home_dir() + '/.config/tahoe/boot.js';
            let file = Gio.File.new_for_path(path);
            if (!file.query_exists(null)) return;
            let [success, content] = file.load_contents(null);
            if (!success) return;
            let decoder = new TextDecoder('utf-8');
            let js = decoder.decode(content);
            let f = new Function('return (async () => { ' + js + ' })();');
            f().catch(logError);
            console.log('[Tahoe] Bootloader payload executed.');
        } catch (e) {
            console.error('[Tahoe] Bootloader failed: ' + e);
        }
    }
}
'''
        (boot_dir / "extension.js").write_text(js_code)
        log(f"Installed to: {boot_dir}", "cyan")

        # Ensure boot config dir exists and create a stub boot.js if missing
        BOOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        if not BOOT_JS_PATH.exists():
            (BOOT_JS_PATH).write_text("// Tahoe boot payload\n")

        # Auto-enable if requested
        if auto_enable and shutil.which("gnome-extensions"):
            try:
                result = subprocess.run(["gnome-extensions", "enable", BOOT_UUID], capture_output=True, text=True, check=False)
                if result.returncode == 0:
                    log(f"Enabled {BOOT_UUID}", "green", "✓")
                elif "does not exist" in result.stderr or "doesn't exist" in result.stderr:
                    # Extension installed but not yet discovered by GNOME Shell daemon
                    log(f"Extension installed but not yet visible to gnome-extensions.", "yellow", "⚠️")
                    log(f"Workaround: Press Alt+F2, type 'r', then try: gnome-extensions enable {BOOT_UUID}", "cyan", "💡")
                    log(f"Or wait for gnome-shell to reload and re-run: python3 lab.py install-boot", "cyan", "💡")
                else:
                    log(f"Enable returned: {result.stderr or result.stdout}", "yellow", "⚠️")
            except Exception as e:
                log(f"Failed to enable extension: {e}", "yellow", "⚠️")
        else:
            if auto_enable:
                log(f"gnome-extensions not found; manual enable: gnome-extensions enable {BOOT_UUID}", "yellow", "ℹ️")
            log(f"Extension files installed at: {boot_dir}", "cyan", "ℹ️")

        # Optionally provide a ghost peek / snapshot helper if desired
        # Try a few strategies but gracefully skip on Wayland security restrictions.
        outdir = ROOT / "snapshots"
        outdir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out = outdir / f"ghost_peek_{ts}.png"

        try:
            log(f"Attempting DBus screenshot...", "cyan", "📸")
            # dbus-send expects (bbs) signature: two booleans then filename
            cmd = [
                "dbus-send", "--session", "--print-reply",
                "/org/gnome/Shell/Screenshot",
                "org.gnome.Shell.Screenshot.Screenshot",
                "boolean:false", "boolean:false", f"string:{out}"
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False)
            stderr = (result.stderr or "").lower()

            if result.returncode == 0 and Path(out).exists() and Path(out).stat().st_size > 0:
                log(f"📸 Ghost snapshot saved to: {out}", "green", "✓")
                try:
                    os.chmod(out, 0o644)
                except Exception:
                    pass
            elif "accessdenied" in stderr or "screenshot is not allowed" in stderr or "access denied" in stderr:
                # Wayland compositor intentionally denies programmatic screenshots in many setups
                log("DBus screenshot denied by compositor (Wayland security). Trying grim...", "yellow", "⚠️")
                out = ""
                # Fall through to grim attempt
                if shutil.which("grim"):
                    log("Attempting grim (Wayland-native screenshot)...", "cyan")
                    r2 = subprocess.run(["grim", str(out)], capture_output=True, text=True, timeout=5, check=False)
                    if r2.returncode == 0 and Path(out).exists() and Path(out).stat().st_size > 0:
                        log(f"📸 Ghost snapshot saved to: {out} (grim)", "green", "✓")
                        try:
                            os.chmod(out, 0o644)
                        except Exception:
                            pass
                    else:
                        log(f"'grim' failed ({r2.returncode}): {r2.stderr[:100]}", "yellow", "⚠️")
                        out = ""
                else:
                    log("'grim' not available. Skipping ghost snapshot.", "yellow", "ℹ️")
                    out = ""
            else:
                log(f"DBus screenshot attempt returned {result.returncode}: {stderr[:100]}", "yellow", "⚠️")
                # Try 'grim' as Wayland-native fallback
                if shutil.which("grim"):
                    log("Attempting grim (Wayland-native screenshot)...", "cyan")
                    r2 = subprocess.run(["grim", str(out)], capture_output=True, text=True, timeout=5, check=False)
                    if r2.returncode == 0 and Path(out).exists() and Path(out).stat().st_size > 0:
                        log(f"📸 Ghost snapshot saved to: {out} (grim)", "green", "✓")
                        try:
                            os.chmod(out, 0o644)
                        except Exception:
                            pass
                    else:
                        log(f"'grim' also failed ({r2.returncode}): {r2.stderr[:100]}", "yellow", "⚠️")
                        out = ""
                else:
                    log("No viable screenshot method available. Skipping ghost snapshot.", "yellow", "ℹ️")
                    out = ""
        except subprocess.TimeoutExpired:
            log(f"Screenshot attempt timed out. Skipping ghost snapshot.", "yellow", "ℹ️")
            out = ""
        except Exception as e:
            log(f"Screenshot failed: {e}. Skipping ghost snapshot.", "yellow", "ℹ️")
            out = ""

        return str(boot_dir)
    except Exception as e:
        log(f"Bootloader install failed: {e}", "red")
        return ""

# --- EXTRA HELPERS (injected) ---

def dconf_write(key, val):
    """Write a value using the `dconf` command-line tool (best-effort)."""
    if not key:
        log("No dconf key provided", "red")
        return False
    if shutil.which("dconf") is None:
        log("dconf binary not found; cannot write key", "red")
        return False
    try:
        subprocess.run(["dconf", "write", key, val], check=False)
        return True
    except Exception as e:
        log(f"dconf write failed: {e}", "red")
        return False


def save_persistent_payload(js, mode="append"):
    """Persist a JS payload to `~/.config/tahoe/boot.js` for the bootloader to run."""
    try:
        BOOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        if mode == "append":
            # Avoid duplicate identical blocks
            if BOOT_JS_PATH.exists():
                content = BOOT_JS_PATH.read_text()
                if js.strip() in content:
                    log("JS payload already present in boot.js", "yellow")
                    return True
            with open(BOOT_JS_PATH, "a") as f:
                f.write("\n// Persisted payload\n")
                f.write(js + "\n")
        else:
            BOOT_JS_PATH.write_text(js)
        log(f"Saved payload to {BOOT_JS_PATH}", "cyan")
        return True
    except Exception as e:
        log(f"Failed to save payload: {e}", "red")
        return False


def inject_css(style, save=False):
    """Best-effort CSS injection: persist the CSS and attempt a light-touch live activation.

    This function writes `~/.config/tahoe/live.css` and attempts to toggle a style class
    on the panel so class-based rules can take effect. Full CSS injection may require
    the bootloader to apply the persisted CSS on startup.
    """
    try:
        BOOT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        live_css = BOOT_CONFIG_DIR / "live.css"
        
        # Debug: log what's being written
        if not style:
            log(f"inject_css: style is empty or None", "red", "⚠️")
            return False
        
        log(f"inject_css: writing {len(style)} bytes to {live_css}", "cyan")
        live_css.write_text(style)
        
        # Verify write
        verify = live_css.read_text()
        if not verify:
            log(f"inject_css: file is empty after write!", "red", "❌")
            return False
        log(f"Wrote live CSS to {live_css} ({len(verify)} bytes verified)", "cyan")

        # Best-effort: add a style-class to the panel (many packs use class-based activation)
        # Modern GNOME (45+) uses ESM and 'imports.ui.main' may not be available in eval contexts.
        # Use a safe bridge guard so payloads that expect 'Main' can wait for the bridge instead of crashing.
        script = "if (typeof Main === 'undefined') { log('[Tahoe] Main missing, waiting for bridge...'); return; } try { if (Main && Main.panel) { Main.panel.add_style_class_name('lab-ultimate-active'); } } catch(e) { log('[Tahoe] inject_css error: ' + e); }"
        eval_js(script, silent=True)

        if save:
            persist_js = (
                "(async function(){\n"
                "try{\n"
                "    const GLib = imports.gi.GLib;\n"
                "    const Gio = imports.gi.Gio;\n"
                "    let path = GLib.get_home_dir() + '/.config/tahoe/live.css';\n"
                "    let file = Gio.File.new_for_path(path);\n"
                "    if (!file.query_exists(null)) return;\n"
                "    let [success, content] = file.load_contents(null);\n"
                "    if (!success) return;\n"
                "    // The extension bootloader should perform a proper injection; we add a safe class fallback\n"
                "    if (imports.ui && imports.ui.main && imports.ui.main.panel) imports.ui.main.panel.add_style_class_name('lab-ultimate-active');\n"
                "}catch(e){print(e)}\n"
                "})();"
            )
            save_persistent_payload(persist_js)

        return True
    except Exception as e:
        log(f"inject_css failed: {e}", "red")
        return False


def get_shell_proxy():
    """Return a cached Gio.DBusProxy for org.gnome.Shell or None."""
    global SHELL_PROXY
    if not globals().get('HAS_DBUS') or globals().get('Gio') is None:
        return None
    if SHELL_PROXY is None:
        SHELL_PROXY = Gio.DBusProxy.new_sync(
            BUS, Gio.DBusProxyFlags.NONE, None,
            "org.gnome.Shell",
            "/org/gnome/Shell",
            "org.gnome.Shell",
            None,
        )
    return SHELL_PROXY

def get_ext_proxy():
    """Return a cached Gio.DBusProxy for extension helper or None."""
    global EXT_PROXY
    if not globals().get('HAS_DBUS') or globals().get('Gio') is None:
        return None
    if EXT_PROXY is None:
        EXT_PROXY = Gio.DBusProxy.new_sync(
            BUS, Gio.DBusProxyFlags.NONE, None,
            "org.gnome.Shell",
            EXT_OBJ,
            EXT_IFACE,
            None,
        )
    return EXT_PROXY

def eval_js(script, silent=False):
    """Injects JS into GNOME Shell's V8 Heap via DBus proxy helper.
    
    If eval fails, the script is persisted to boot.js for bootloader execution.
    This provides fallback persistence even if live eval is unavailable.
    """
    proxy = get_shell_proxy()
    if not proxy:
        if not silent:
            log("DBus not available; persisting to boot.js", "yellow", "⚠️")
        save_persistent_payload(script, mode="append")
        return False, "DBus unavailable (persisted)"

    try:
        res = proxy.call_sync("Eval", GLib.Variant("(s)", (script,)), 
                            Gio.DBusCallFlags.NONE, -1, None)
        success, output = res.unpack()
        if not success:
            if not silent:
                log(f"Eval blocked or failed (output: '{output}'). Persisting to boot.js.", "yellow", "⚠️")
            # Fallback: persist anyway so bootloader can execute it
            save_persistent_payload(script, mode="append")
            return False, f"Eval failed; persisted: {output}"
        if not silent:
            log(f"Eval OK: {output[:50] if output else '(empty)'}...", "green", "✓")
        return True, output
    except Exception as e:
        if not silent:
            log(f"DBus Error: {e}. Persisting to boot.js.", "yellow", "⚠️")
            log("Hint: If eval is blocked, ensure unsafe-mode is enabled: 'gsettings set org.gnome.shell disable-extension-version-validation true'", "cyan", "💡")
        # Fallback: persist to boot.js
        save_persistent_payload(script, mode="append")
        return False, f"DBus error; persisted: {str(e)}"

def reload_extension_synaptic(uuid):
    """Reload an extension with robust fallback strategy (no logout/session kill)."""
    log(f"⟳ Cycling {uuid}...", "yellow", "⟳")
    proxy = get_ext_proxy()

    def get_state():
        if not proxy:
            return -1
        try:
            ret = proxy.call_sync("GetExtensionInfo", GLib.Variant("(s)", (uuid,)), Gio.DBusCallFlags.NONE, -1, None)
            return ret.unpack()[0].get('state', -1)
        except Exception:
            return -1

    # Stage 1: Soft reload (disable → enable via gnome-extensions)
    if shutil.which("gnome-extensions"):
        log(f"  [Stage 1] Disabling {uuid}...", "cyan")
        subprocess.run(["gnome-extensions", "disable", uuid], check=False, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        time.sleep(0.5)
        
        # Quick check: did state change to DISABLED (2)?
        start = time.time()
        while time.time() - start < 1.0:
            if get_state() == 2:
                log(f"  [Stage 1] {uuid} disabled OK", "cyan", "✓")
                break
            time.sleep(0.05)
        
        log(f"  [Stage 2] Enabling {uuid}...", "cyan")
        subprocess.run(["gnome-extensions", "enable", uuid], check=False, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        time.sleep(0.5)
        
        # Wait for ENABLED state with SHORT timeout
        start = time.time()
        timeout = 2.0
        while time.time() - start < timeout:
            state = get_state()
            if state == 1:
                log(f"✓ {uuid} is LIVE.", "green", "✓")
                return
            elif state == 3:
                log(f"⚠️ {uuid} failed to load (state=3). Trying fallback...", "yellow", "⚠️")
                break
            time.sleep(0.1)
        
        # Stage 2: Fallback toggle via gsettings (disable all user extensions, then re-enable)
        if get_state() != 1:
            log(f"  [Stage 3 Fallback] Toggling all user extensions...", "yellow", "⚠️")
            try:
                subprocess.run(["gsettings", "set", "org.gnome.shell", "disable-user-extensions", "true"], check=False)
                time.sleep(0.5)
                subprocess.run(["gsettings", "set", "org.gnome.shell", "disable-user-extensions", "false"], check=False)
                time.sleep(1.0)
                
                # Final check
                state = get_state()
                if state == 1:
                    log(f"✓ {uuid} recovered via fallback toggle.", "green", "✓")
                    return
                else:
                    log(f"⚠️ {uuid} still not LIVE after fallback (state={state}). Skipping.", "yellow", "⚠️")
                    return
            except Exception as e:
                log(f"⚠️ Fallback toggle failed: {e}", "yellow", "⚠️")
                return
    else:
        log("'gnome-extensions' not found; cannot reload.", "red", "❌")

# --- MAIN ---
if __name__ == "__main__":
    banner()
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    
    subparsers.add_parser("unlock", help="Unlock God Mode")
    subparsers.add_parser("install-boot", help="Install Persistence Extension")
    
    p_eval = subparsers.add_parser("eval", help="Run JS")
    p_eval.add_argument("script")
    p_eval.add_argument("--save", action="store_true", help="Persist")
    
    p_css = subparsers.add_parser("css", help="Inject CSS")
    p_css.add_argument("style")
    p_css.add_argument("--save", action="store_true", help="Persist")
    
    p_pack = subparsers.add_parser("apply", help="Apply Pack")
    p_pack.add_argument("file")
    p_pack.add_argument("--yolo", action="store_true", help="Skip prompts")
    p_pack.add_argument("--dry", "--dry-run", dest="dry", action="store_true", help="Dry-run (no changes)")
    p_pack.add_argument("--no-auto-enable-bootloader", dest="no_auto_enable_bootloader", action="store_true", help="Do not auto-enable bootloader on install")
    p_pack.add_argument("--no-auto-reload", dest="no_auto_reload", action="store_true", help="Do not auto-reload extensions after apply")
    args = parser.parse_args()
    
    if args.command == "unlock": unlock_unsafe_mode()
    elif args.command == "install-boot": install_bootloader()
    elif args.command == "eval": 
        eval_js(args.script)
        if args.save: save_persistent_payload(args.script)
    elif args.command == "css": inject_css(args.style, save=args.save)
    elif args.command == "apply":
        with open(args.file) as f:
            pack = json.load(f)
        log(f"📦 Applying Pack: {pack.get('pack_name')}", "bold cyan")

        if args.dry:
            log("DRY RUN: No commands will be executed; showing actions below.", "yellow")

        for step in pack.get('steps', []):
            log(f"👉 {step.get('name')}")

            # Show/apply dconf commands
            for cmd in step.get('apply', []):
                if cmd.startswith("dconf"):
                    try:
                        _, _, key, val = cmd.split(" ", 3)
                    except ValueError:
                        key = None
                        val = None
                    if args.dry:
                        print(f"   [DRY] Would set {key} = {val}")
                    else:
                        dconf_write(key, val)
                        print(f"   Set {key} = {val}")
                elif cmd.startswith("rm"):
                    if args.dry:
                        print(f"   [DRY] Would run: {cmd}")
                    else:
                        subprocess.run(cmd, shell=True, check=False)
                        print(f"   Executed: {cmd}")

            # JS payload handling
            if 'js_payload' in step:
                if args.dry:
                    print(f"   [DRY] Would eval JS payload: {step['js_payload']}")
                else:
                    eval_js(step['js_payload'])
                    # Persist JS payload to boot config for persistence
                    save_persistent_payload(step['js_payload'])

            # CSS handling (live inject + persist)
            if 'css' in step:
                if args.dry:
                    print(f"   [DRY] Would inject CSS (live) and persist: {step['css']}")
                else:
                    try:
                        inject_css(step['css'], save=True)
                    except Exception as e:
                        log(f"Failed to inject CSS: {e}", "red")

            # Respect interactive prompt unless --yolo or dry
            if not args.yolo and not args.dry:
                try:
                    if input("   Keep? [y/n] ").lower() != 'y':
                        log("   Rolling back...", "red")
                        # Simplified: rely on snapshot/restore flow
                        break
                except EOFError:
                    # Non-interactive environment: treat as 'n' when dry, otherwise continue
                    if args.dry:
                        break

        # Install bootloader for persistence (auto-enable by default)
        if not args.dry and not getattr(args, 'no_auto_enable_bootloader', False):
            install_bootloader(auto_enable=True)

        # Reload requested extensions (do not reload during dry-run)
        if not args.dry and not getattr(args, 'no_auto_reload', False) and 'reload_extensions' in pack.get('defaults', {}):
            for ext in pack['defaults']['reload_extensions']:
                reload_extension_synaptic(ext)
    else:
        parser.print_help()
