#!/usr/bin/env python3
import sys, os, json, time
from pathlib import Path

# Add project root to path to import lab
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))
import lab

APPROVALS_FILE = ROOT / "reports" / "cycle_018_approvals.json"

def main():
    print("\n\n=== GNOME MATERIAL LAB: INTERACTIVE REVIEW ===")
    print("Commands: [y]es, [n]o, [s]kip, [r]eplay, [q]uit")
    
    # 1. Load History
    approvals = {}
    if APPROVALS_FILE.exists():
        try: approvals = json.loads(APPROVALS_FILE.read_text())
        except: pass
    
    # 2. Get Blueprints (Recursive)
    blueprints = []
    for f in (ROOT / "blueprints").rglob("*.json"):
         rel = f.relative_to(ROOT / "blueprints")
         blueprints.append(str(rel.with_suffix('')))
    
    blueprints = sorted(blueprints)
    
    if "core/base_default" in blueprints: blueprints.remove("core/base_default")
    # Base Default is our reset point, not something to review per se (it's the baseline)
    
    print(f"Found {len(blueprints)} blueprints. {len(approvals)} already reviewed.")

    try:
        for idx, bp in enumerate(blueprints, 1):
            if bp in approvals:
                # print(f"Skipping {bp} ({approvals[bp]})")
                continue

            print(f"\n----------------------------------------------------------------")
            print(f"[{idx}/{len(blueprints)}] REVIEWING: {bp}")
            print(f"----------------------------------------------------------------")
            
            # Apply
            print(">> Resetting to Base...")
            lab.apply(["core/base_default"])
            print(f">> Applying {bp}...")
            lab.apply([bp], clear=False) # Overlay content
            
            # Interactive Loop
            while True:
                choice = input(f"--> Approve '{bp}'? (y/n/s/r/q): ").lower().strip()
                
                if choice == 'y':
                    approvals[bp] = "APPROVED"
                    break
                elif choice == 'n':
                    approvals[bp] = "REJECTED"
                    break
                elif choice == 's':
                    print("Skipped.")
                    break
                elif choice == 'r':
                    print("Replaying...")
                    lab.apply(["base_default"])
                    time.sleep(0.5)
                    lab.apply([bp], clear=False)
                elif choice == 'q':
                    print("Quitting. Progress saved.")
                    save(approvals)
                    return
                else:
                    print("Invalid choice.")
            
            # Save incrementally
            save(approvals)
            
    except KeyboardInterrupt:
        print("\nInterrupted.")
        save(approvals)

    print("\n\n=== REVIEW COMPLETE ===")
    print(json.dumps(approvals, indent=2))

def save(data):
    APPROVALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    APPROVALS_FILE.write_text(json.dumps(data, indent=2))
    print(f"Saved to {APPROVALS_FILE.name}")

if __name__ == "__main__":
    # Ensure run as correct user handling done by lab.py logic, but we might need sudo for do_root wrappers?
    # No, this script calls lab.py functions directly. lab.py handles calls.
    # But wait, lab.py uses subprocess to call 'gsettings'.
    # If this script is run as root, lab.py check fails.
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print("❌ Error: Do not run as root. Run as user 'toxic'.")
        sys.exit(1)
        
    main()
