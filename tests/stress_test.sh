#!/usr/bin/env bash
# stress_test.sh

# 1. Generate massive stdout (approx 200KB)
for i in {1..2000}; do
  echo "This is line $i of the massive output to test the intelligent truncation feature of llm_command_helper v7.0"
done

# 2. Touch the same file many times to test deduplication
TARGET_FILE="$PWD/stress_touch_target"
for i in {1..50}; do
  touch "$TARGET_FILE"
done

# 3. Try to touch a suspicious file (if we have permission, or just try)
# We use /dev/null as a safe "system" path that might be filtered or flagged
touch /dev/null
