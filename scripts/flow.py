#!/usr/bin/env python3
import sys, os, json, time, shutil, datetime
from pathlib import Path

# Add project root to path to import lab
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
import lab

# ANSI Colors
C_RESET = "\033[0m"
C_CYAN = "\033[96m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_RED = "\033[91m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_BLUE = "\033[94m"

def main():
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print(f"{C_RED}❌ Error: Do not run as root. Run as user 'toxic'.{C_RESET}")
        sys.exit(1)

    print(f"\n{C_BOLD}{C_BLUE}=== GNOME MATERIAL LAB: SINGULARITY FLOW ==={C_RESET}")
    print(f"{C_DIM}Compose, Mix, Apply, and Save.{C_RESET}\n")
    
    # 1. Load Catalog (Flat)
    blueprints = load_catalog()

    while True:
        # TUI Header
        print(f"\n{C_BOLD}--- Composition Station ---{C_RESET}")
        
        # Display Current Selection
        selection = [b for b in blueprints if b['selected']]
        if selection:
            print(f"{C_BOLD}Active Mix:{C_RESET} {C_GREEN}{', '.join([b['id'] for b in selection])}{C_RESET}")
        else:
            print(f"{C_DIM}Active Mix: (Empty){C_RESET}")
        
        # Grouped List
        groups = {}
        for b in blueprints:
             prefix = b['id'].split('_')[0]
             if prefix not in groups: groups[prefix] = []
             groups[prefix].append(b)
        
        idx = 1
        for group in sorted(groups.keys()):
            print(f"\n{C_BOLD}{group.upper()}{C_RESET}")
            for b in sorted(groups[group], key=lambda x: x['id']):
                mark = f"{C_GREEN}[x]{C_RESET}" if b['selected'] else "[ ]"
                desc = b['name']
                # Truncate desc
                if len(desc) > 30: desc = desc[:27] + "..."
                
                print(f"  {idx:2}. {mark} {C_CYAN}{b['id']:<35}{C_RESET} {C_DIM}{desc}{C_RESET}")
                b['menu_idx'] = idx
                idx += 1

        print(f"\n{C_YELLOW}Actions:{C_RESET} [N]umber, [A]ll, [C]lear, [S]ave Preset, [G]O Apply, [Q]uit")
        choice = input(f"{C_BOLD}Flow > {C_RESET}").lower().strip()
        
        if choice == 'q':
            sys.exit(0)
        elif choice == 'g':
            if not selection:
                print("Nothing selected.")
                continue
            apply_composition([b['id'] for b in selection])
            
        elif choice == 's':
            if not selection:
                print("Nothing selected to save.")
                continue
            save_composition(selection)
            
        elif choice == 'a':
             for b in blueprints: b['selected'] = True
        elif choice == 'c':
             for b in blueprints: b['selected'] = False
        elif choice.isdigit():
            i = int(choice)
            found = next((b for b in blueprints if b.get('menu_idx') == i), None)
            if found: found['selected'] = not found['selected']
        else:
            # Fuzzy string match?
            pass

def load_catalog():
    blueprints = []
    for f in sorted((ROOT / "blueprints").glob("*.json")):
        if f.name.startswith("_"): continue
        if "package.json" in f.name: continue
        try:
            data = json.loads(f.read_text())
            # Skip base_default from the list to allow it to be implicit or explicit?
            # User might want to explicitly not reset?
            # Let's include everything except manifest
            blueprints.append({
                "id": f.stem,
                "name": data.get("name", f.stem),
                "type": data.get("type", "mixed"),
                "data": data, # Cache data for saving
                "selected": False
            })
        except: pass
    return blueprints

def apply_composition(ids):
    print(f"\n{C_BOLD}>>> APPLYING...{C_RESET}")
    reset = input("Reset to Base Checkpoint first? [Y/n]: ").lower().strip()
    if reset != 'n':
        print(f"{C_DIM}Resetting...{C_RESET}")
        lab.apply(["core_base_default"])
    
    print(f"Mixing {len(ids)} atoms...")
    if not lab.check_conflicts(ids):
        proceed = input(f"{C_RED}Conflicts detected. Proceed anyway? [y/N]: {C_RESET}").lower().strip()
        if proceed != 'y': return

    lab.apply(ids, clear=False)
    print(f"\n{C_GREEN}✔ Composition Active.{C_RESET}")
    input(f"{C_DIM}(Press Enter to continue){C_RESET}")

def save_composition(selection):
    print(f"\n{C_BOLD}>>> SAVE COMPOSITION{C_RESET}")
    name = input("Enter preset name (e.g. 'my_neon_night'): ").strip().replace(" ", "_").lower()
    if not name: return
    
    filename = f"user_{name}.json"
    target = ROOT / "blueprints" / filename
    
    if target.exists():
        over = input(f"{C_RED}File exists. Overwrite? [y/N]: {C_RESET}").lower()
        if over != 'y': return

    # MERGE LOGIC
    composite = {
        "id": f"user.{name}",
        "name": f"User Preset: {name}",
        "description": f"Generated by Flow on {datetime.datetime.now().isoformat()}",
        "created_from": [b['id'] for b in selection],
        "dconf": {},
        "css": "/* Auto-Generated Composite */\n",
        "js": "// Auto-Generated Composite\n"
    }
    
    for b in selection:
        data = b['data']
        # Merge DConf
        if "dconf" in data:
            for schema, keys in data["dconf"].items():
                if schema not in composite["dconf"]: composite["dconf"][schema] = {}
                composite["dconf"][schema].update(keys)
        # Append CSS
        if "css" in data and data["css"]:
            composite["css"] += f"\n/* From {b['id']} */\n{data['css']}\n"
        # Append JS
        if "js" in data and data["js"]:
            composite["js"] += f"\n// From {b['id']}\n{data['js']}\n"

    target.write_text(json.dumps(composite, indent=2))
    print(f"{C_GREEN}✔ Saved to blueprints/{filename}{C_RESET}")
    # Reload catalog? We just exit for now or let usage loop continue
    print(f"{C_DIM}Restart Flow to see it in the list.{C_RESET}")
    time.sleep(1)

if __name__ == "__main__":
    main()
