package main

import (
	"strings"
	"testing"
)

func TestLex(t *testing.T) {
	tests := []struct{ source, want string }{
		{`let x = 5;`, `let x = 5 ;`},
		{`letter`, `letter`},             // one name, not let + ter
		{`a<=b`, `a <= b`},               // two characters, one token
		{`1.5 # a comment`, `1.5`},       // the comment is gone
		{`"jollof rice"`, `jollof rice`}, // the quotes are gone
		{`ẹja = 2`, `ẹja = 2`},           // Yoruba names work
	}
	for _, tt := range tests {
		var words []string
		for _, tok := range Lex(tt.source) {
			if tok.Kind != End {
				words = append(words, tok.Text)
			}
		}
		if got := strings.Join(words, " "); got != tt.want {
			t.Errorf("Lex(%s) = %s, want %s", tt.source, got, tt.want)
		}
	}
}

func TestLexMistakes(t *testing.T) {
	tests := []struct{ source, want string }{
		{"let a = 1;\nlet b = @;", `line 2: I don't know the character '@'`},
		{`print "rice;`, `line 1: this text has no closing quote`},
	}
	for _, tt := range tests {
		err := guard(func() { Lex(tt.source) })
		if err == nil || err.Error() != tt.want {
			t.Errorf("got %v, want %s", err, tt.want)
		}
	}
}
