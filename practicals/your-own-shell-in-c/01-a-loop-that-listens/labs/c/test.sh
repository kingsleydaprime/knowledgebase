#!/bin/sh
# Gives lines to danfo and compares what comes back.
danfo=$1
passed=0
failed=0

check() { # check LINES WANTED
    got=$(printf '%s\n' "$1" | "$danfo" 2>&1)
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check 'ls -l /tmp' '[ls][-l][/tmp]'
check '   ls    -l   ' '[ls][-l]'
check 'echo "jollof rice"' '[echo][jollof rice]'
check "echo 'jollof rice'" '[echo][jollof rice]'
check 'echo jollof" "rice' '[echo][jollof rice]'
check 'echo "it'"'"'s hot"' "[echo][it's hot]"
check 'echo ""' '[echo][]'
check '' ''
check 'echo "rice' 'danfo: a quote is never closed'

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
