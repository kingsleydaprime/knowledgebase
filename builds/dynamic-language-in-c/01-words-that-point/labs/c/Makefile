CFLAGS = -std=c17 -Wall -Wextra -Werror=switch -g -O2

suya: *.c *.h
	$(CC) $(CFLAGS) *.c -o suya -lm

test: suya
	sh test.sh ./suya

clean:
	rm -f suya

.PHONY: test clean
