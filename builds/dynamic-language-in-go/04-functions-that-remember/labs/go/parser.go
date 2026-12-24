package main

import "strconv"

// Parser walks along the tokens and builds the tree.
type Parser struct {
	tokens []Token
	pos    int
}

// Parse turns tokens into a list of statements.
func Parse(tokens []Token) []Node {
	p := &Parser{tokens: tokens}
	var program []Node
	for p.peek().Kind != End {
		program = append(program, p.statement())
	}
	return program
}

// Four small helpers do all the walking.

func (p *Parser) peek() Token { return p.tokens[p.pos] }

func (p *Parser) next() Token {
	t := p.tokens[p.pos]
	if t.Kind != End {
		p.pos++
	}
	return t
}

func (p *Parser) match(kind Kind) bool {
	if p.peek().Kind != kind {
		return false
	}
	p.next()
	return true
}

func (p *Parser) expect(kind Kind) Token {
	t := p.next()
	if t.Kind != kind {
		found := t.Text
		if t.Kind == End {
			found = string(End)
		}
		fail(t.Line, "expected %s but found %s", kind, found)
	}
	return t
}

// Statements.

func (p *Parser) statement() Node {
	switch {
	case p.match("let"):
		name := p.expect(Name)
		p.expect("=")
		value := p.expression()
		p.expect(";")
		return Let{name, value}
	case p.match("print"):
		value := p.expression()
		p.expect(";")
		return Print{value}
	case p.match("if"):
		cond := p.expression()
		then := p.block()
		if !p.match("else") {
			return If{cond, then, nil}
		}
		if p.peek().Kind == "if" { // else if
			return If{cond, then, p.statement()}
		}
		return If{cond, then, p.block()}
	case p.match("fn"):
		return p.function()
	case p.match("return"):
		return p.returnValue()
	case p.match("while"):
		cond := p.expression()
		return While{cond, p.block()}
	case p.peek().Kind == "{":
		return p.block()
	}
	value := p.expression()
	p.expect(";")
	return ExprStmt{value}
}

func (p *Parser) block() Block {
	p.expect("{")
	var body []Node
	for p.peek().Kind != "}" && p.peek().Kind != End {
		body = append(body, p.statement())
	}
	p.expect("}")
	return Block{body}
}

// Expressions.

// strength says how tightly each operator holds the values beside it.
var strength = map[Kind]int{
	"or": 1, "and": 2,
	"==": 3, "!=": 3,
	"<": 4, "<=": 4, ">": 4, ">=": 4,
	"+": 5, "-": 5,
	"*": 6, "/": 6, "%": 6,
}

func (p *Parser) expression() Node {
	left := p.binary(1)
	if p.peek().Kind != "=" {
		return left
	}
	equals := p.next()
	target, ok := left.(Var)
	if !ok {
		fail(equals.Line, "only a name can go on the left of =")
	}
	return Assign{target.Name, p.expression()}
}

// binary reads operators that are at least as strong as min.
func (p *Parser) binary(min int) Node {
	left := p.unary()
	for strength[p.peek().Kind] >= min {
		op := p.next()
		right := p.binary(strength[op.Kind] + 1)
		left = Binary{left, op, right}
	}
	return left
}

func (p *Parser) unary() Node {
	if k := p.peek().Kind; k == "-" || k == "!" {
		op := p.next()
		return Unary{op, p.unary()}
	}
	return p.call()
}

func (p *Parser) primary() Node {
	t := p.next()
	switch t.Kind {
	case Number:
		n, _ := strconv.ParseFloat(t.Text, 64)
		return Literal{n}
	case String:
		return Literal{t.Text}
	case "true":
		return Literal{true}
	case "false":
		return Literal{false}
	case "nil":
		return Literal{nil}
	case Name:
		return Var{t}
	case "(":
		inside := p.expression()
		p.expect(")")
		return inside
	case End:
		fail(t.Line, "the program stopped where I expected a value")
	}
	fail(t.Line, "expected a value but found %s", t.Text)
	return nil
}
