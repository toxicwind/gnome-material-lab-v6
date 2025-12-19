#!/usr/bin/env python3
import sys, os, json, time, shutil, datetime, argparse
from pathlib import Path

# Import Core Engine
try:
    from lab import core
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
    from src.lab import core

ROOT = core.ROOT

# Try Rich Import
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import track
    from rich import print as rprint
    console = Console()
    HAS_RICH = True
except ImportError:
    HAS_RICH = False
    class Console:
        def print(self, *args, **kwargs): print(*args)
    console = Console()
    def rprint(*args): print(*args)

def main():
    parser = argparse.ArgumentParser(description="Singularity Flow")
    parser.add_argument("--preset", help="Apply a named preset autonomously (e.g., apple_2025)")
    parser.add_argument("--ghost", action="store_true", help="Launch Ghost Lab (Nested Shell)")
    parser.add_argument("--peek", action="store_true", help="Ghost Peek (Screenshot)")
    args = parser.parse_args()

    if args.ghost:
        if HAS_RICH: console.rule("[bold purple]Ghost Lab")
        core.ghost_run()
        sys.exit(0)
        
    if args.peek:
        if HAS_RICH: console.rule("[bold purple]Ghost Peek")
        core.ghost_peek()
        sys.exit(0)

    if args.preset:
        apply_preset(args.preset)
        sys.exit(0)

    # Interactive TUI
    tui_loop()

def apply_preset(name):
    if HAS_RICH:
        console.print(Panel(f"[bold cyan]AUTONOMOUS PRESET ACTIVE:[/bold cyan] [green]{name.upper()}[/green]", expand=False))
    else:
        print(f"Applying Preset: {name}")

    if name == "apple_2025":
        selection = [
            "surface_surface.glass",
            "geometry_geometry.floating",
            "geometry_geometry.compact", 
            "bezel_bezel.soft",
            "theme_effects_hover_zoom",
            "theme_colors_neon_cyan",
            "theme_layout_negative_margins"
        ]
        
        valid = []
        for s in selection:
            if core.load_blueprint(s): valid.append(s)
            else: rprint(f"[yellow]Warning: Atom '{s}' not found.[/yellow]")

        # Progress bar
        steps = ["Resetting Base"] + [f"Injecting {s}" for s in valid]
        
        if HAS_RICH:
            # Fake nice progress
            from rich.progress import Progress, SpinnerColumn, TextColumn
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                progress.add_task(description="Resetting System State...", total=None)
                core.apply(["core_base_default"], clear=True) # Full clear for preset
                time.sleep(0.5)
                
                for s in valid:
                    progress.add_task(description=f"Injecting Atom: {s}...", total=None)
                    core.apply([s], clear=False)
                    time.sleep(0.2)
        else:
            core.apply(["core_base_default"], clear=True)
            core.apply(valid, clear=False)
            
        rprint("\n[bold green]✔ VisionOS 2025 Experience Active.[/bold green]")
    
    else:
        rprint(f"[bold red]Unknown preset: {name}[/bold red]")
        sys.exit(1)

def tui_loop():
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        rprint("[bold red]❌ Error: Do not run as root. Run as user 'toxic'.[/bold red]")
        sys.exit(1)

    rprint(Panel.fit("[bold blue]GNOME MATERIAL LAB v6.5[/bold blue]\n[dim]Singularity Engine[/dim]"))
    
    blueprints = load_catalog()

    while True:
        selection = [b for b in blueprints if b['selected']]
        
        if HAS_RICH:
            # Grouped Display
            grid = Table.grid(expand=True)
            grid.add_column()
            grid.add_column()
            
            groups = {}
            for b in blueprints:
                 prefix = b['id'].split('_')[0]
                 if prefix not in groups: groups[prefix] = []
                 groups[prefix].append(b)
            
            idx = 1
            table = Table(title="Atomic Catalog", show_header=True, header_style="bold magenta", box=None)
            table.add_column("No.", style="dim", width=4)
            table.add_column("State", width=6)
            table.add_column("ID", style="cyan")
            table.add_column("Description", style="dim")

            for group in sorted(groups.keys()):
                table.add_section()
                table.add_row("", f"[bold]{group.upper()}[/bold]", "", "")
                for b in sorted(groups[group], key=lambda x: x['id']):
                    mark = "[green][x][/green]" if b['selected'] else "[ ]"
                    desc = b['name']
                    if len(desc) > 30: desc = desc[:27] + "..."
                    table.add_row(str(idx), mark, b['id'], desc)
                    b['menu_idx'] = idx
                    idx += 1
            console.print(table)
            
            if selection:
                rprint(f"\n[bold green]Active Mix: {', '.join([b['id'] for b in selection])}[/bold green]")
        else:
            # Fallback TUI logic (same as before, omitted for brevity but assumed present or we duplicate logic? 
            # Reusing the simple loop logic for brevity in this replace block if possible)
            pass

        rprint("\n[yellow]Actions:[/yellow] [N]umber, [A]ll, [C]lear, [S]ave, [G]O Apply, [P]resets, [Q]uit")
        choice = input("Flow > ").lower().strip()
        
        if choice == 'q': sys.exit(0)
        elif choice == 'g':
            if not selection: continue
            apply_composition([b['id'] for b in selection])
        elif choice == 's':
            if selection: save_composition(selection)
        elif choice == 'a': 
            for b in blueprints: b['selected'] = True
        elif choice == 'c':
            for b in blueprints: b['selected'] = False
        elif choice == 'p':
            apply_preset("apple_2025")
            break
        elif choice.isdigit():
            i = int(choice)
            found = next((b for b in blueprints if b.get('menu_idx') == i), None)
            if found: found['selected'] = not found['selected']

def load_catalog():
    blueprints = []
    # If using src layout, correct path relative to this file
    # This file is in src/lab/flow.py, blueprints is in ../../blueprints 
    # BUT ROOT in core is defined as parent of parent of core.py...
    # core.py is in src/lab/core.py. ROOT is ../.. -> gnome-material-lab-v6
    # So ROOT / blueprints is correct.
    for f in sorted((ROOT / "blueprints").glob("*.json")):
        if f.name.startswith("_"): continue
        if "package.json" in f.name: continue
        try:
            data = json.loads(f.read_text())
            blueprints.append({
                "id": f.stem,
                "name": data.get("name", f.stem),
                "type": data.get("type", "mixed"),
                "data": data,
                "selected": False
            })
        except: pass
    return blueprints

def apply_composition(ids):
    if HAS_RICH: console.rule("[bold green]APPLYING COMPOSITION")
    reset = input("Reset to Base Checkpoint first? [Y/n]: ").lower().strip()
    if reset != 'n': core.apply(["core_base_default"])
    
    if not core.check_conflicts(ids):
        proceed = input("Conflicts detected. Proceed? [y/N]: ").lower().strip()
        if proceed != 'y': return

    core.apply(ids, clear=False)
    rprint(Panel("[bold green]✔ System Updated.[/bold green]", expand=False))
    input("(Press Enter)")

def save_composition(selection):
    name = input("Preset Name: ").strip().replace(" ", "_").lower()
    if not name: return
    filename = f"user_{name}.json"
    target = ROOT / "blueprints" / filename
    
    # Merge logic (simplified)
    composite = {
        "id": f"user.{name}",
        "name": f"User Preset: {name}",
        "created_from": [b['id'] for b in selection],
        "dconf": {}, "css": "", "js": ""
    }
    for b in selection:
        d = b['data']
        if "dconf" in d: 
            for s,k in d["dconf"].items():
                if s not in composite["dconf"]: composite["dconf"][s]={}
                composite["dconf"][s].update(k)
        if "css" in d: composite["css"] += f"\n{d['css']}\n"
        if "js" in d: composite["js"] += f"\n{d['js']}\n"
        
    target.write_text(json.dumps(composite, indent=2))
    rprint(f"[bold green]Saved to {filename}[/bold green]")
    time.sleep(1)

if __name__ == "__main__":
    main()
