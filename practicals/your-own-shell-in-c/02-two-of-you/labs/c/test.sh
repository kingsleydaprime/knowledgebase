#!/bin/sh
# Gives lines to danfo, then compares what it printed and its exit status.
danfo=$1
passed=0
failed=0

check() { # check LINES WANTED STATUS
    got=$(printf '%s\n' "$1" | "$danfo" 2>&1)
    status=$?
    if [ "$got" = "$2" ] && [ "$status" -eq "$3" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s (%s)\n  got:    %s (%s)\n' "$1" "$2" "$3" "$got" "$status"
    fi
}

check 'echo jollof rice' 'jollof rice' 0
check 'echo "jollof   rice"' 'jollof   rice' 0
check 'true' '' 0
check 'false' '' 1
check 'sh -c "exit 7"' '' 7
check 'nosuchcommand' 'danfo: nosuchcommand: command not found' 127
check '/tmp' 'danfo: /tmp: Permission denied' 126
check "sh -c 'kill -9 \$\$'" '' 137
check 'false
echo still here' 'still here' 0

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
