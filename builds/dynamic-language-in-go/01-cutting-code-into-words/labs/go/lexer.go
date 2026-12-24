package main

import (
	"strings"
	"unicode"
)

// Lex cuts the source code into tokens.
func Lex(source string) []Token {
	src := []rune(source)
	var tokens []Token
	line, i := 1, 0
	add := func(kind Kind, text string) {
		tokens = append(tokens, Token{kind, text, line})
	}

	for i < len(src) {
		c := src[i]
		start := i
		switch {
		case c == '\n':
			line++
			i++
		case unicode.IsSpace(c):
			i++
		case c == '#': // a comment runs to the end of the line
			for i < len(src) && src[i] != '\n' {
				i++
			}
		case isDigit(c):
			for i < len(src) && isDigit(src[i]) {
				i++
			}
			if i+1 < len(src) && src[i] == '.' && isDigit(src[i+1]) {
				i++
				for i < len(src) && isDigit(src[i]) {
					i++
				}
			}
			add(Number, string(src[start:i]))
		case unicode.IsLetter(c) || c == '_':
			for i < len(src) && (unicode.IsLetter(src[i]) || isDigit(src[i]) || src[i] == '_') {
				i++
			}
			word := string(src[start:i])
			if keywords[word] {
				add(Kind(word), word)
			} else {
				add(Name, word)
			}
		case c == '"':
			i++
			for i < len(src) && src[i] != '"' && src[i] != '\n' {
				i++
			}
			if i == len(src) || src[i] == '\n' {
				fail(line, "this text has no closing quote")
			}
			add(String, string(src[start+1:i]))
			i++
		default:
			if i+1 < len(src) {
				two := string(src[i : i+2])
				if two == "==" || two == "!=" || two == "<=" || two == ">=" {
					add(Kind(two), two)
					i += 2
					continue
				}
			}
			if !strings.ContainsRune("+-*/%()<>=!{},;", c) {
				fail(line, "I don't know the character %q", c)
			}
			add(Kind(string(c)), string(c))
			i++
		}
	}
	add(End, "")
	return tokens
}

func isDigit(c rune) bool { return c >= '0' && c <= '9' }
