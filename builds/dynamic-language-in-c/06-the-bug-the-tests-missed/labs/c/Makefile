CFLAGS = -std=c17 -Wall -Wextra -Werror=switch -g -O2

suya: *.c *.h
	$(CC) $(CFLAGS) *.c -o suya -lm

test: suya
	sh test.sh ./suya

# Collects at every new object, so a missing root shows itself at once.
stress: *.c *.h
	$(CC) $(CFLAGS) -DSTRESS *.c -o suya-stress -lm
	sh test.sh ./suya-stress

clean:
	rm -f suya suya-stress

.PHONY: test stress clean
