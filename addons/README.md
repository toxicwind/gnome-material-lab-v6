Addons directory

This folder contains example addon / pack JSON files compatible with the `lab.py` pack apply flow.

Schema notes:
- `pack_id`: machine id for the pack
- `pack_name`: human readable name
- `description`: short description
- `defaults.reload_extensions`: array of extension UUIDs to reload after apply
- `steps`: ordered steps. Each step may contain `apply` (array of shell commands), `js_payload` (string), or `css` (string)

Usage:
- Apply a pack: `./lab.py apply addons/openbar_ultimate_hybrid.json`
- By default the apply is live. Use `--dry`/`--dry-run` to run a dry preview.
