# TAHOE TASKS — Active Frontier (vMAX)

## Current Cycle Tasks (Cycle 3)

- [ ] Improve extension reload strategy (Reactor C: reduce timeout, use fallback toggle)
- [ ] Implement multi-monitor seam-safe clipping (Phase F)
- [ ] Fix snapshot backend to use DBus method (Phase G)
- [ ] Add material tokens system (CSS vars + JS map)
- [ ] Implement optical corrections (radius, shadow, specular edge)

- [ ] META: Regenerate tasks + reactors + token discipline

## PASS Checklist (Current State)
- [x] A) Canonical pack applies end-to-end → dconf OK, persists OK
- [x] B) dconf/gsettings verified by reads → ✓ PASS
- [x] C) js_eval observable marker with evidence → ✓ PASS (fallback persistence)
- [x] D) css_live visible + persistence verified → ✓ PASS (118 bytes)
- [ ] E) Extension reload without logout/hang → ✗ FAIL (still times out)
- [ ] F) Multi-monitor seam-safe implemented → ⊘ NOT STARTED
- [ ] G) Snapshot works on GNOME Wayland → ✗ FAIL (nested shell approach doesn't work)

## History (Cycle 2 Completed)

- [x] Fix live.css empty-file bug (false alarm resolved)
- [x] Improve install_bootloader error handling (Reactor A)
- [x] Verify all persistence artifacts (100% confirmed)

## Cycle 1 History

- [x] A: Verify dconf writes persisted
- [x] B: Fix js_eval evidence marker (fallback persistence added)
- [x] C: Verify css_live persistence
- [x] D: Fix extension install uuid mismatch (Reactor A diagnosis)
- [x] E: Fix snapshot backend for GNOME Wayland (Reactor B diagnosis)

