# NEXT — Cycle 3 Frontier Tasks

## Task 1: Reduce extension reload timeout + add fallback toggle (Reactor C)

### Trigger
From pack_apply_full.log:
```
• ⟳ Cycling openbar@neuromorph...
• ⚠️ openbar@neuromorph reload timed out.
```

### Root Cause
reload_extension_synaptic waits up to 5 seconds for extension state change. DBus polling may be too slow or extension doesn't transition.

### Smallest Patch
Reduce timeout to 2 seconds, skip DBus polling if state unchanged, add gsettings fallback toggle.

---

## Task 2: Use DBus Screenshot method instead of nested gnome-shell (Phase G)

### Trigger
```
compositor doesn't support the screen capture protocol
```
Nested shell approach doesn't work on GNOME 49.2 Wayland/Mutter.

### Smallest Patch
Replace nested shell with dbus-send call to org.gnome.Shell.Screenshot.Screenshot method.

