#!/bin/bash
set -euo pipefail
mkdir -p reports/cycle_007
LOG="reports/cycle_007/resilience.jsonl"
: > "$LOG"

log_result() {
  local test_name="$1"
  local status="$2"
  local notes="$3"
  local ts=$(date -Iseconds)
  jq -nc \
    --arg name "$test_name" \
    --arg status "$status" \
    --arg notes "$notes" \
    --arg ts "$ts" \
    '{test:$name, status:$status, notes:$notes, timestamp:$ts}' >> "$LOG"
  echo ">>> $test_name: $status ($notes)"
}

# Test 1: Invalid JSON
echo "1. Invalid JSON Test"
echo "{ bad_json: " > tests/invalid.json
if ./llm_command_helper python3 lab.py apply tests/invalid.json 2>&1 | grep -q "Blueprint not found"; then
     # lab.py loads with json.loads, which raises JSONDecodeError. 
     # Actually lab.py code catches errors in load_blueprint? 
     # Looking at lab.py: load_blueprint returns None if not found, but if file exists and is bad JSON, json.loads raises exception not caught inside load_blueprint (it is called directly).
     # So llm_command_helper should fail.
     log_result "Invalid JSON" "FAIL" "Expected failure, but got 'Blueprint not found' or success?"
elif [ $? -ne 0 ]; then
     log_result "Invalid JSON" "PASS" "Graceful crash/exit on bad JSON"
else
     log_result "Invalid JSON" "FAIL" "Unexpected success"
fi
# Note: Since set -e is on, we need to handle the failure. 
# actually the above 'if' handles the exit code check.

# Test 2: Missing Config Dir
echo "2. Missing Config Dir"
rm -rf /home/toxic/.config/tahoe
./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null
if [ -d "/home/toxic/.config/tahoe" ] && [ -f "/home/toxic/.config/tahoe/boot.js" ]; then
    log_result "Recreate Config" "PASS" "Directory recreated"
else
    log_result "Recreate Config" "FAIL" "Directory missing"
fi

# Test 3: Deleted Payload (Runtime resilience)
echo "3. Deleted Payload"
# Reset first
./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null
rm /home/toxic/.config/tahoe/boot.js
# Apply something else
./llm_command_helper python3 lab.py apply blueprints/cycle_001_decay.json >/dev/null
if [ -f "/home/toxic/.config/tahoe/boot.js" ]; then
    log_result "Restore Payload" "PASS" "boot.js matched restored/updated"
else
    log_result "Restore Payload" "FAIL" "boot.js missing after apply"
fi

# Test 4: Read-Only Payload (Permission Handling)
echo "4. Read-Only Payload"
chmod 400 /home/toxic/.config/tahoe/boot.js
if ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null 2>&1; then
    log_result "RO Payload" "FAIL" "Overwrote RO file unexpectedly (or python ignored perms)"
else
    log_result "RO Payload" "PASS" "Refused to overwrite RO file (Expected PermissionError)"
fi
chmod 644 /home/toxic/.config/tahoe/boot.js

# Test 5: Corrupt Log (Append Check)
echo "5. Corrupt Log"
echo "CORRUPT_LINE_GARBAGE" >> /home/toxic/.config/tahoe/status.log
if ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null; then
    log_result "Corrupt Log" "PASS" "Appended despite garbage"
else
    log_result "Corrupt Log" "FAIL" "Crashed on corrupt log"
fi

# Test 6: Missing CSS
echo "6. Missing CSS"
rm /home/toxic/.config/tahoe/live.css
./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null
if [ -f "/home/toxic/.config/tahoe/live.css" ]; then
    log_result "Restore CSS" "PASS" "live.css recreated"
else
    log_result "Restore CSS" "FAIL" "live.css missing"
fi

# Test 7: Read-Only Log
echo "7. Read-Only Log"
chmod 400 /home/toxic/.config/tahoe/status.log
if ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null 2>&1; then
    log_result "RO Log" "FAIL" "Wrote to RO log unexpectedly"
else
    log_result "RO Log" "PASS" "Refused to write RO log"
fi
chmod 644 /home/toxic/.config/tahoe/status.log

# Test 8: Read-Only CSS
echo "8. Read-Only CSS"
chmod 400 /home/toxic/.config/tahoe/live.css
if ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null 2>&1; then
    log_result "RO CSS" "FAIL" "Wrote to RO CSS unexpectedly"
else
    log_result "RO CSS" "PASS" "Refused to write RO CSS"
fi
chmod 644 /home/toxic/.config/tahoe/live.css

# Test 9: Invalid CSS Content (Passthrough)
echo "9. Invalid CSS Content"
echo '{"css": "INVALID_CSS_SYNTAX :::"}' > tests/bad_css.json
if ./llm_command_helper python3 lab.py apply tests/bad_css.json >/dev/null; then
    if grep -q "INVALID_CSS_SYNTAX" /home/toxic/.config/tahoe/live.css; then
        log_result "Invalid CSS" "PASS" "Wrote invalid CSS (Passthrough)"
    else
        log_result "Invalid CSS" "FAIL" "Did not write content"
    fi
else
    log_result "Invalid CSS" "FAIL" "Crashed on application"
fi

# Test 10: Invalid JS Content (Passthrough)
echo "10. Invalid JS Content"
echo '{"js": "function(syntax_error"}' > tests/bad_js.json
if ./llm_command_helper python3 lab.py apply tests/bad_js.json >/dev/null; then
    if grep -q "syntax_error" /home/toxic/.config/tahoe/boot.js; then
        log_result "Invalid JS" "PASS" "Wrote invalid JS (Passthrough)"
    else
        log_result "Invalid JS" "FAIL" "Did not write content"
    fi
else
    log_result "Invalid JS" "FAIL" "Crashed on application"
fi

# Test 11: Blocking File (Config Dir Collision)
echo "11. Blocking File"
rm -rf /home/toxic/.config/tahoe
touch /home/toxic/.config/tahoe
if ./llm_command_helper python3 lab.py apply blueprints/base_default.json >/dev/null 2>&1; then
    log_result "Blocking File" "FAIL" "Succeeded despite blocking file?"
else
    log_result "Blocking File" "PASS" "Failed on blocking file (Expected)"
fi
rm /home/toxic/.config/tahoe

# Test 12: Empty Blueprint
echo "12. Empty Blueprint"
echo '{}' > tests/empty.json
# lab.py returns "No valid blueprints loaded" (log) but exit code?
# check return function apply(names): if not settings: log("No...", "X"); return.
# It returns None. implicitly. So exit code 0 usually?
# We check logs.
OUT=$(./llm_command_helper python3 lab.py apply tests/empty.json)
if echo "$OUT" | grep -q "No valid blueprints"; then
    log_result "Empty Blueprint" "PASS" "Handled empty blueprint gracefully"
else
    log_result "Empty Blueprint" "FAIL" "Unexpected output: $OUT"
fi

cat "$LOG"
