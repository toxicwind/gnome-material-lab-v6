#!/usr/bin/env bash
# Runs the ghost shell, waits for it to render, takes a picture, kills it.
echo "👻 STARTING GHOST PEEK (Auto-Screenshot)..."
echo "   Stand by for 5 seconds..."

# 1. Start nested shell in background
dbus-run-session -- gnome-shell --nested --wayland &
PID=$!

# 2. Wait for render
sleep 5

# 3. Take screenshot (Try gnome-screenshot first, fallback to grim)
TIMESTAMP=$(date +%H%M%S)
OUT="$HOME/ghost_peek_$TIMESTAMP.png"

if command -v gnome-screenshot &> /dev/null; then
    gnome-screenshot -f "$OUT"
elif command -v grim &> /dev/null; then
    grim "$OUT"
else
    echo "❌ No screenshot tool found (install gnome-screenshot or grim)."
fi

# 4. Kill shell
kill $PID 2>/dev/null || true

echo "📸 Snapshot saved to: $OUT"
echo "   Opening..."
xdg-open "$OUT"
