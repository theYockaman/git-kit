#!/usr/bin/env bash
set -euo pipefail

# Test script for CLI modes and argument parsing

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_SCRIPT="$SCRIPT_DIR/bin/git-utility"

if [ ! -f "$BIN_SCRIPT" ]; then
  echo "Test failure: script not found at $BIN_SCRIPT"
  exit 2
fi

echo "Testing git-utility CLI modes..."

# Test 1: --help flag shows help
echo -n "Test 1: --help flag... "
if bash "$BIN_SCRIPT" --help | grep -q "git-utility - Git Repository Management Tool"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: --help did not show help message"
  exit 1
fi

# Test 2: -h flag shows help
echo -n "Test 2: -h flag... "
if bash "$BIN_SCRIPT" -h | grep -q "USAGE:"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: -h did not show help message"
  exit 1
fi

# Test 3: No arguments shows help
echo -n "Test 3: No arguments shows help... "
if bash "$BIN_SCRIPT" | grep -q "git-utility - Git Repository Management Tool"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: No arguments did not show help message"
  exit 1
fi

# Test 4: Unknown command shows error
echo -n "Test 4: Unknown command error... "
OUTPUT=$(bash "$BIN_SCRIPT" unknown-command 2>&1 || true)
if echo "$OUTPUT" | grep -q "Unknown command"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: Unknown command did not show error"
  exit 1
fi

# Test 5: Help shows all supported commands
echo -n "Test 5: Help shows all commands... "
HELP_OUTPUT=$(bash "$BIN_SCRIPT" --help)
if echo "$HELP_OUTPUT" | grep -q "install-repo" && \
   echo "$HELP_OUTPUT" | grep -q "pull-repo" && \
   echo "$HELP_OUTPUT" | grep -q "push-repo" && \
   echo "$HELP_OUTPUT" | grep -q "config-git" && \
   echo "$HELP_OUTPUT" | grep -q "clean-history" && \
   echo "$HELP_OUTPUT" | grep -q "delete"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: Help does not show all commands"
  exit 1
fi

# Test 6: Help shows backup integration info
echo -n "Test 6: Help shows backup integration... "
if bash "$BIN_SCRIPT" --help | grep -q "BACKUP INTEGRATION"; then
  echo "✓ PASS"
else
  echo "✗ FAIL: Help does not show backup integration info"
  exit 1
fi

echo ""
echo "All tests passed! ✓"
exit 0
