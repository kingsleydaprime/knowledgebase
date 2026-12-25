package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestPrograms(t *testing.T) {
	tests := []struct{ name, source, want string }{
		{"call", `fn add(a, b) { return a + b; } print add(2, 3);`, "5"},
		{"no return gives nil", `fn f() {} print f();`, "nil"},
		{"return leaves a loop", `fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();`, "3"},
		{"recursion", `fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);`, "6765"},
		{"closures keep their own numbers", `
			fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
			let a = make(); let b = make();
			a(); a();
			print a(); print b();`, "3\n1"},
		{"a function uses the scope it was made in", `
			let x = "outside";
			fn show() { print x; }
			fn run() { let x = "inside"; show(); }
			run();`, "outside"},
		{"a function is a value", `fn hi() {} print hi;`, "<fn hi>"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			var out bytes.Buffer
			if err := run(tt.source, &out); err != nil {
				t.Fatal(err)
			}
			if got := strings.TrimSpace(out.String()); got != tt.want {
				t.Errorf("got %q, want %q", got, tt.want)
			}
		})
	}
}

func TestMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{`let x = 5; x();`, "line 1: only functions can be called"},
		{"fn f(a) {}\nf();", "line 2: f needs 1 values, but got 0"},
		{`fn f() { return f(); } f();`, "line 1: f called itself too many times"},
	}
	for _, tt := range tests {
		err := run(tt.source, &bytes.Buffer{})
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s\n got %v\nwant %s", tt.source, err, tt.want)
		}
	}
}
