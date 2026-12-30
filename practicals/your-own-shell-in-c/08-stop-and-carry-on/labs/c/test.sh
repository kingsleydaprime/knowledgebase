#!/bin/sh
# Gives lines to danfo, then compares what it printed and its exit status.
danfo=$1
export F=$(mktemp) # an empty file, removed at the end
trap 'rm -f "$F"' EXIT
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
check 'cd /usr
pwd' '/usr' 0
check 'cd /nowhere' 'danfo: cd: /nowhere: No such file or directory' 1
check "export FOOD=amala
sh -c 'echo \$FOOD'" 'amala' 0
check 'export FOOD=amala
echo "I want $FOOD"' 'I want amala' 0
check "echo '\$HOME'" '$HOME' 0
check 'sh -c "exit 7"
echo $?' '7' 0
check 'echo $' '$' 0
check 'echo a$NOTHING_HERE.' 'a.' 0
check 'exit 3
echo never' '' 3
check 'false
exit' '' 1
check 'echo jollof > $F
cat < $F' 'jollof' 0
check 'echo jollof>$F
echo suya >> $F
cat $F' 'jollof
suya' 0
check 'ls /nowhere 2> $F
wc -l < $F' '1' 0
check 'echo "2 > 1"' '2 > 1' 0
check 'cat < /nowhere' 'danfo: /nowhere: No such file or directory' 1
check 'echo hi >' 'danfo: a file name is missing after < or >' 2
check '> $F' 'danfo: there is no command to run' 2
check 'echo jollof | tr a-z A-Z' 'JOLLOF' 0
check 'printf "rice\nbeans\nrice\n" | sort | uniq | wc -l' '2' 0
check 'echo hi|cat|cat|cat|cat' 'hi' 0
check 'false | true' '' 0
check 'true | false' '' 1
check 'yes | head -n 1' 'y' 0
check 'echo "a | b"' 'a | b' 0
check 'cd /usr
cd / | cat
pwd' '/usr' 0
check 'sh -c "sleep 0.2; echo later" &
echo first
sleep 0.5' 'first
later' 0
check 'sleep 0.1 &
sleep 0.3
echo $?' '0' 0
check 'false &
echo $?' '0' 0
check 'echo "salt & pepper"' 'salt & pepper' 0
check 'sleep 1 & echo hi' 'danfo: & must be the last thing on the line' 2
check 'sleep 0.3 &
jobs' '[1] running   sleep 0.3 &' 0
check 'sleep 0.3 &
jobs | cat' '[1] running   sleep 0.3 &' 0
check 'sleep 0.1 &
sleep 0.3
jobs' '' 0
check 'fg' 'danfo: jobs can only be moved from a terminal' 1
check '&' 'danfo: there is no command to run' 2
check 'echo hi |' 'danfo: there is no command to run' 2

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
