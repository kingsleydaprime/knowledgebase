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

check 'print 1 + 2 * 3;' '7'
check 'print "₦" + 1500 * 2;' '₦3000'
check 'let a = 1; { let a = 2; print a; } print a;' '2
1'
check 'let a = 1; { a = 2; } print a;' '2'
check 'print false and 1 / 0;' 'false'
check 'fn f() {} print f(); print f;' 'nil
<fn f>'
check 'fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();' '3'
check 'fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);' '6765'
check 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
let a = make(); let b = make(); a(); a(); print a(); print b();' '3
1'
check 'let x = "outside"; fn show() { print x; }
fn go() { let x = "inside"; show(); } go();' 'outside'

check 'let a = 1;
print b;' "line 2: I don't know the name b"
check 'let a = 1; let a = 2;' 'line 1: a already exists here'
check 'print 1 / 0;' "line 1: can't divide by zero"
check 'print "rice" * 2;' 'line 1: * needs numbers, but got rice'
check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let b = @;' "line 1: I don't know the character '@'"
check 'fn f(a) {}
f();' 'line 2: f needs 1 values, but got 0'
check 'fn f() { return f(); } f();' 'line 1: f called itself too many times'

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
