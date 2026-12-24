package main

// Kind says what sort of word a token is.
type Kind string

const (
	Number Kind = "number"
	String Kind = "string"
	Name   Kind = "name"
	End    Kind = "end of file"
)

// Token is one word of the program. For keywords and symbols,
// the Kind is the text itself, such as "let" or "+".
type Token struct {
	Kind Kind
	Text string
	Line int
}

var keywords = map[string]bool{
	"let": true, "print": true, "if": true, "else": true, "while": true,
	"fn": true, "return": true, "true": true, "false": true, "nil": true,
	"and": true, "or": true,
}
