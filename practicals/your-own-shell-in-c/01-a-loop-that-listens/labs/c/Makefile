CFLAGS = -std=gnu17 -Wall -Wextra -g -O2

danfo: *.c *.h
	$(CC) $(CFLAGS) *.c -o danfo

test: danfo
	sh test.sh ./danfo

clean:
	rm -f danfo

.PHONY: test clean
