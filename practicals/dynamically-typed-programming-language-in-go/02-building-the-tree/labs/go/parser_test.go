package main

import "testing"

func TestParse(t *testing.T) {
	tests := []struct{ source, want string }{
		{`1 + 2 * 3;`, `(+ 1 (* 2 3))`},
		{`(1 + 2) * 3;`, `(* (+ 1 2) 3)`},
		{`10 - 3 - 2;`, `(- (- 10 3) 2)`},
		{`-2 + 5;`, `(+ (- 2) 5)`},
		{`a = b = 3;`, `(= a (= b 3))`},
		{`n < 2 or n == 5 and ok;`, `(or (< n 2) (and (== n 5) ok))`},
		{`if a { print 1; } else if b { print 2; }`, `(if a (block (print 1)) (if b (block (print 2))))`},
		{`while i < 3 { i = i + 1; }`, `(while (< i 3) (block (= i (+ i 1))))`},
	}
	for _, tt := range tests {
		if got := Show(Parse(Lex(tt.source))[0]); got != tt.want {
			t.Errorf("%s\n got %s\nwant %s", tt.source, got, tt.want)
		}
	}
}

func TestParseMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{"let price = 5\nprint price;", "line 2: expected ; but found print"},
		{`print 2 +`, "line 1: the program stopped where I expected a value"},
		{`2 = 5;`, "line 1: only a name can go on the left of ="},
		{`{ print 1;`, "line 1: expected } but found end of file"},
	}
	for _, tt := range tests {
		err := guard(func() { Parse(Lex(tt.source)) })
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s: got %v, want %s", tt.source, err, tt.want)
		}
	}
}
