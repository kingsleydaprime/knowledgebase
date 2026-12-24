#!/bin/sh
# Runs small Suya programs and compares what they print.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    got=$("$suya" "$file" 2>&1)
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check '1 + 2 * 3;' '(+ 1 (* 2 3))'
check '10 - 3 - 2;' '(- (- 10 3) 2)'
check 'n < 2 or ok;' '(or (< n 2) ok)'
check '(1 + 2) * 3;' '(* (+ 1 2) 3)'
check 'a = b = -c;' '(= a (= b (- c)))'
check 'let x = "rice"; print x;' '(let x "rice")
(print x)'
check 'if a { b; } else if c { d; }' '(if a (block b) (if c (block d)))'

check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let = 5;' 'line 1: expected a name but found ='
check 'print 1 +' 'line 1: the program stopped where I expected a value'
check '1 = 2;' 'line 1: only a name can go on the left of ='

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
