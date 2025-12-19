#!/bin/bash
set -euo pipefail
mkdir -p reports/cycle_006
LOG="reports/cycle_006/matrix.jsonl"
export PYTHONPATH="${PYTHONPATH:-}:$(pwd)/src"
: > "$LOG"

# Helper to verify files exist and are owned by user
verify_ownership() {
  local f="$1"
  if [[ ! -f "$f" ]]; then echo "MISSING"; return; fi
  if [[ $(stat -c '%U:%G' "$f") != "toxic:toxic" ]]; then echo "BAD_OWNER"; return; fi
  echo "OK"
}

apply_and_verify() {
  local bp="$1"
  echo "----------------------------------------------------------------"
  echo ">>> Testing Blueprint: $bp"
  
  # 1. Reset (Quietly)
  # echo "    [Resetting to base_default...]"
  # ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null 2>&1
  
  # 2. Apply Candidate (With visible output)
  echo "    [Applying candidate...]"
  local start=$(date +%s%N)
  local status="FAIL"
  
  if python3 -m lab.core apply "$bp"; then
      status="PASS"
  else
      echo "    [!!!] FAILED to apply $bp"
      status="FAIL"
  fi
  local end=$(date +%s%N)
  local dur_ms=$(( (end - start) / 1000000 ))

  # 3. Verify files and ownership
  local boot_state=$(verify_ownership "/home/toxic/.config/tahoe/boot.js")
  local css_state=$(verify_ownership "/home/toxic/.config/tahoe/live.css")
  
  # Hashes
  local boot_hash="MISSING"
  local css_hash="MISSING"
  if [[ -f "/home/toxic/.config/tahoe/boot.js" ]]; then
    boot_hash=$(sha256sum /home/toxic/.config/tahoe/boot.js | awk '{print $1}')
  fi
  if [[ -f "/home/toxic/.config/tahoe/live.css" ]]; then
    css_hash=$(sha256sum /home/toxic/.config/tahoe/live.css | awk '{print $1}')
  fi

  # 4. Log to JSONL
  jq -nc \
    --arg bp "$bp" \
    --arg status "$status" \
    --argjson dur "$dur_ms" \
    --arg boot_s "$boot_state" \
    --arg css_s "$css_state" \
    --arg boot_h "$boot_hash" \
    --arg css_h "$css_hash" \
    '{blueprint:$bp, status:$status, duration_ms:$dur, verification:{boot_state:$boot_s, css_state:$css_s, boot_hash:$boot_h, css_hash:$css_h}}' >> "$LOG"
    
  echo "    Result: $status (${dur_ms}ms)"
}

# Find all JSON blueprints
# Find all JSON blueprints (Flat Catalog)
BLUES=$(find blueprints -maxdepth 1 -name "*.json" ! -name "_*" ! -name "package.json" | sort)

for b in $BLUES; do
  apply_and_verify "$b"
done

echo "================================================================"
echo "Matrix Complete. Summary:"
cat "$LOG" | jq -r '"[\(.status)] \(.blueprint) (\(.duration_ms)ms)"'
