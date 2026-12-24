#!/bin/sh
# Cuts small Suya programs into tokens and compares the words.
suya=$1
file=$(mktemp)
trap 'rm -f "$file"' EXIT
passed=0
failed=0

check() { # check PROGRAM WANTED
    printf '%s' "$1" > "$file"
    # Keep only the words, on one line, to make the tests easy to read.
    got=$("$suya" "$file" 2>&1 | sed 's/^line [0-9]*  [a-z]* *//' | tr '\n' ' ' | sed 's/ end of file $//; s/ *$//')
    if [ "$got" = "$2" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED: %s\n  wanted: %s\n  got:    %s\n' "$1" "$2" "$got"
    fi
}

check 'let x = 5;' 'let x = 5 ;'
check 'letter' 'letter'
check 'a<=b' 'a <= b'
check '1.5 # a comment' '1.5'
check '"jollof rice"' 'jollof rice'
check 'ẹja' 'ẹja'
check 'let b = @;' "let b = line 1: I don't know the character '@'"
check 'print "rice;' 'print line 1: this text has no closing quote'
check '12abc' "line 1: a number can't run into a name"

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
