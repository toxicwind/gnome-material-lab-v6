#!/usr/bin/env python3
import sys, os, json, time, shutil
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
C_BOLD = "\033[1m"
C_DIM = "\033[2m"

def main():
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print("❌ Error: Do not run as root. Run as user 'toxic'.")
        sys.exit(1)

    print(f"\n{C_BOLD}=== GNOME MATERIAL LAB: ATOMIC COMPOSER ==={C_RESET}")
    print(f"{C_DIM}Select components to mix into your theme.{C_RESET}\n")
    
    # 1. Load Catalog (Flat)
    blueprints = []
    for f in sorted((ROOT / "blueprints").glob("*.json")):
        if f.name.startswith("_"): continue
        try:
            data = json.loads(f.read_text())
            blueprints.append({
                "id": f.stem,
                "name": data.get("name", f.stem),
                "type": data.get("type", "mixed"),
                "selected": False
            })
        except: pass

    # Filter out core/base_default from selection list (it's implicit or separate)
    # Actually, let's keep it but unselected, or remove it. 
    # User probably wants to layer ON TOP of base.
    blueprints = [b for b in blueprints if "base_default" not in b["id"]]

    cursor = 0
    
    while True:
        # Clear screen (partial) or just print list
        # detailed implementation: simple reprint loop
        # For a true TUI we'd use curses, but let's do a reliable simpler CLI toggle
        
        print(f"\n{C_BOLD}Current Selection:{C_RESET}")
        selection = [b['id'] for b in blueprints if b['selected']]
        if not selection: print(f"  {C_DIM}(None){C_RESET}")
        else: 
            for s in selection: print(f"  {C_GREEN}+ {s}{C_RESET}")
            
        print(f"\n{C_BOLD}Available Atoms:{C_RESET}")
        for idx, bp in enumerate(blueprints):
            mark = f"{C_GREEN}[x]{C_RESET}" if bp['selected'] else "[ ]"
            # Highlight groups
            prefix = bp['id'].split('_')[0]
            desc = bp['name']
            print(f"  {idx+1:2}. {mark} {C_CYAN}{bp['id']:<40}{C_RESET} {C_DIM}{desc}{C_RESET}")
            
        print("\nCommands: [N]umber to toggle, [A]ll, [N]one, [G]O Apply, [Q]uit")
        choice = input(f"{C_YELLOW}Compose > {C_RESET}").lower().strip()
        
        if choice == 'q':
            sys.exit(0)
        elif choice == 'g':
            if not selection:
                print("Nothing selected.")
                continue
            apply_composition(selection)
            break
        elif choice == 'a':
            for b in blueprints: b['selected'] = True
        elif choice == 'n':
            for b in blueprints: b['selected'] = False
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(blueprints):
                blueprints[idx]['selected'] = not blueprints[idx]['selected']
        else:
            # Try to match name
            found = False
            for b in blueprints:
                if choice in b['id']:
                    b['selected'] = not b['selected']
                    found = True
            if not found: print("Invalid command.")

def apply_composition(selection):
    print(f"\n{C_BOLD}>>> APPYING COMPOSITION...{C_RESET}")
    
    # 1. Reset first?
    reset = input("Reset to Base Default first? [y/N]: ").lower().strip()
    if reset == 'y':
        print("Resetting...")
        lab.apply(["core_base_default"])
    
    # 2. Apply Selected
    print(f"Mixing {len(selection)} atoms...")
    # Check for conflicts first
    lab.check_conflicts(selection)
    
    # Apply
    lab.apply(selection, clear=False)
    print(f"\n{C_GREEN}✔ Composition Active.{C_RESET}")

if __name__ == "__main__":
    main()
