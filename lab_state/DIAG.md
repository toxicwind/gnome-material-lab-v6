# Diagnostic Signatures & Reactors

## Reactor A: Extension UUID Mismatch
**Signature:**
```
Extension "<uuid>" does not exist
```

**Root cause:** Directory name ≠ metadata.json uuid

**Fix pathway:**
1. List extension dir: `ls ~/.local/share/gnome-shell/extensions/ | grep tahoe`
2. Read uuid from metadata: `grep uuid ~/.local/share/gnome-shell/extensions/tahoe-boot@material-lab/metadata.json`
3. Compare directory name vs uuid in JSON
4. If mismatch: rename directory OR fix metadata.json uuid
5. Verify: `gnome-extensions info tahoe-boot@material-lab`

---

## Reactor B: Compositor Protocol Missing
**Signature:**
```
compositor doesn't support the screen capture protocol
```

**Root cause:** Attempted wlroots screencopy on non-wlroots compositor (GNOME Mutter)

**Fix pathway:**
1. Detect session: `echo $XDG_SESSION_TYPE && gnome-shell --version`
2. If GNOME/Wayland: use DBus method instead of wlroots
3. If X11: use gnome-screenshot or import
4. Re-run snapshot with correct backend

---

## Reactor C: Extension Reload Timeout
**Signature:**
```
<extension> reload timed out
```

**Root cause:** Extension state not transitioning or DBus polling too aggressive

**Fix pathway:**
1. Capture state: `gnome-extensions info <uuid>`
2. Check logs: `journalctl --user -b | grep -i <name> | tail -20`
3. Try safe ladder:
   - a) disable then enable
   - b) reset then enable
   - c) toggle all user extensions (gsettings)
4. Verify post-reload: `gnome-extensions info <uuid> | grep -i state`

---

## Reactor D: js_eval Empty Result
**Signature:**
```
❌ Eval Failed: 
(empty output)
```

**Root cause:** DBus Eval not permitted (unsafe-mode off) or DBus unavailable

**Fix pathway:**
1. Check unsafe-mode: `gsettings get org.gnome.shell disable-extension-version-validation`
2. If false: enable with `gsettings set org.gnome.shell disable-extension-version-validation true`
3. Verify DBus session: `echo $DBUS_SESSION_BUS_ADDRESS`
4. Re-run eval with marker: `Main.panel.add_style_class_name('tahoe-active')`
5. Verify: screenshot or `dbus-send` test

---

## Reactor E: Persistence Not Verified
**Signature:**
```
No file evidence of boot.js or live.css
```

**Root cause:** Payload written but path not confirmed

**Fix pathway:**
1. List: `ls -la ~/.config/tahoe/`
2. Read: `cat ~/.config/tahoe/boot.js`
3. Verify bootloader loads it: check extension.js logic
4. Add post-apply verification: `file ~/.config/tahoe/boot.js`


---

## Environment: Missing `python3-gobject` / `gi` Import Error
**Signature:**
```
❌ FATAL: Missing 'python3-gobject'. Install via system package manager.
```

**Root cause:** The `lab.py` CLI uses GObject Introspection (`gi.repository.Gio`, `GLib`, etc.). On some systems this is provided by the system package `python3-gi` or by a conda/micromamba package `pygobject` (conda-forge). If the active Python interpreter cannot import `gi` the tool exits with the message above.

**Fix pathways:**
- System package (Debian/Ubuntu): `sudo apt install python3-gi gir1.2-gtk-3.0` (requires sudo)
- Conda/micromamba (recommended for isolated setups):
   - `micromamba install -n <env> -c conda-forge pygobject pycairo gobject-introspection dbus-python`
   - then `micromamba activate <env>` and re-run `python3 lab.py`

**Notes:** The repository includes a helper `lab_state/` ledger. We recommend using a named micromamba environment (e.g., `ag-intel`) and installing the `pygobject` stack from `conda-forge` to avoid needing sudo on developer machines.

