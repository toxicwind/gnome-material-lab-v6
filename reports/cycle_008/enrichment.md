# Cycle 008: Web/MCP Enrichment

**Source Data**: `github-search-api` CLI
**Focus**: GNOME Shell JS Patterns (Animation, I/O, Stability)

## 1. Research Findings

### Animation & Clutter
- **Tweening**: Legacy `Tweener` is deprecated in favor of native Clutter implicit animations or `ease()`.
- **Snippet**: `actor.ease({ opacity: 255, duration: 250, mode: Clutter.AnimationMode.EASE_OUT_QUAD });`
- **Instability**: References found to "triland shape" artifacts and crashes when modifying layout properties (`StBoxLayout`) dynamically.

### File I/O & Telemetry
- **Gio / GLib**: Standard pattern uses `Gio.File.new_for_path(path).replace_contents(...)`.
- **Async pitfalls**: Blocking main thread with sync I/O causes shell freezes (WATCHDOG soft lockups).
- **Streaming**: `output_stream.write_bytes(bytes, null)` is preferred for appending telemetry.

### Styling
- **St.Bin / St.Widget**: `style_class` property is the primary hook.
- **Dynamic CSS**: Unloading/reloading `live.css` via `St.ThemeContext.get_for_stage(global.stage).get_theme().load_stylesheet(...)` is robust.

## 2. Implementation Candidates (Cycle 009)

1.  **Metric Sentinel** (Performance)
    - **JS**: Hook `Main.layoutManager` to measure frame delta.
    - **CSS**: Red border flash on frame drop (>16ms).
    - **Telemetry**: Log `fps_drop` event.

2.  **Scap Marker** (Escalation)
    - **JS**: Perform specific, traceable syscalls (e.g., `touch /dev/shm/tahoe_mark`).
    - **CSS**: "Recording" indicator overlay.
    - **Telemetry**: Log `marker_emitted` with timestamp for correlation.

3.  **Visual Noise** (Chaos)
    - **JS**: Randomly attach `ease()` animations to panel actors.
    - **CSS**: Apply `filter: blur(2px)` to random elements.
    - **Telemetry**: Log `chaos_injection` count.

4.  **Traversal Crawler** (Introspection)
    - **JS**: Recursively walk `global.stage` actor tree.
    - **CSS**: Outline visited actors.
    - **Telemetry**: Dump actor count + depth to log.

5.  **IO Stressor** (Resilience)
    - **JS**: Rapid-fire logs to `status.log` via async channel.
    - **CSS**: Progress bar indicating buffer fill.
    - **Telemetry**: Throughput (lines/sec).

## 3. Recommendation
**Candidate 2 (Scap Marker)** aligns best with the "Escalation" and "Pure Emergence" goals, creating a verifiable link between User Space (JS) and Kernel Space (Scap/Strace).
