package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestPrograms(t *testing.T) {
	tests := []struct{ name, source, want string }{
		{"order of work", `print 1 + 2 * 3;`, "7"},
		{"text and numbers join", `print "₦" + 1500 * 2;`, "₦3000"},
		{"shadowing", `let a = 1; { let a = 2; print a; } print a;`, "2\n1"},
		{"assignment reaches outwards", `let a = 1; { a = 2; } print a;`, "2"},
		{"loop", `let i = 0; while i < 3 { print i; i = i + 1; }`, "0\n1\n2"},
		{"and stops early", `print false and 1 / 0;`, "false"},
		{"zero is true", `if 0 { print "yes"; } else { print "no"; }`, "yes"},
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
		{"let a = 1;\nprint b;", "line 2: I don't know the name b"},
		{`let a = 1; let a = 2;`, "line 1: a already exists here"},
		{`print 1 / 0;`, "line 1: can't divide by zero"},
		{`print "rice" * 2;`, "line 1: * needs numbers, but got rice"},
	}
	for _, tt := range tests {
		err := run(tt.source, &bytes.Buffer{})
		if err == nil || err.Error() != tt.want {
			t.Errorf("%s: got %v, want %s", tt.source, err, tt.want)
		}
	}
}
