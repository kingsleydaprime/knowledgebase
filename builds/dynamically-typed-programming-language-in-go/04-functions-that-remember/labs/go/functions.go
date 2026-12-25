package main

// The new pieces of the tree.

// Fn makes a function: fn add(a, b) { return a + b; }
type Fn struct {
	Name   Token
	Params []Token
	Body   Block
}

// Return leaves a function with a value: return a + b;
type Return struct{ Value Node }

// Call uses a function: add(2, 3)
type Call struct {
	Fn    Node
	Paren Token
	Args  []Node
}

// Function is a value, like a number is. It remembers the scope it was made in.
type Function struct {
	fn   Fn
	home *Env
}

func (f *Function) String() string { return "<fn " + f.fn.Name.Text + ">" }

// Reading them.

func (p *Parser) function() Node {
	name := p.expect(Name)
	p.expect("(")
	var params []Token
	for p.peek().Kind != ")" {
		params = append(params, p.expect(Name))
		if !p.match(",") {
			break
		}
	}
	p.expect(")")
	return Fn{name, params, p.block()}
}

func (p *Parser) returnValue() Node {
	if p.match(";") {
		return Return{Literal{nil}}
	}
	value := p.expression()
	p.expect(";")
	return Return{value}
}

// call reads a value, then any brackets after it: counter()()
func (p *Parser) call() Node {
	value := p.primary()
	for p.peek().Kind == "(" {
		paren := p.next()
		var args []Node
		for p.peek().Kind != ")" {
			args = append(args, p.expression())
			if !p.match(",") {
				break
			}
		}
		p.expect(")")
		value = Call{value, paren, args}
	}
	return value
}

// Running them.

const maxDepth = 1000

func (in *Interp) call(n Call) any {
	f, ok := in.eval(n.Fn).(*Function)
	if !ok {
		fail(n.Paren.Line, "only functions can be called")
	}
	if len(n.Args) != len(f.fn.Params) {
		fail(n.Paren.Line, "%s needs %d values, but got %d", f.fn.Name.Text, len(f.fn.Params), len(n.Args))
	}

	scope := NewEnv(f.home)
	for i, param := range f.fn.Params {
		scope.Define(param, in.eval(n.Args[i]))
	}

	in.depth++
	if in.depth > maxDepth {
		fail(n.Paren.Line, "%s called itself too many times", f.fn.Name.Text)
	}
	in.block(f.fn.Body, scope)
	in.depth--

	result := in.result
	in.returning, in.result = false, nil
	return result
}
