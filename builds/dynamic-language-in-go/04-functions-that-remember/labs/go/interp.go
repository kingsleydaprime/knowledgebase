package main

import (
	"fmt"
	"io"
	"math"
)

// Interp runs a tree. env is the scope we are in right now.
type Interp struct {
	out io.Writer
	env *Env

	depth     int  // how many calls are open right now
	returning bool // a return has happened, and we are on our way out
	result    any  // the value being returned
}

func NewInterp(out io.Writer) *Interp {
	return &Interp{out: out, env: NewEnv(nil)}
}

// Run does each statement of the program in order.
func (in *Interp) Run(program []Node) {
	for _, s := range program {
		in.exec(s)
		if in.returning {
			break // a return outside any function ends the program
		}
	}
}

// exec does one statement.
func (in *Interp) exec(n Node) {
	switch n := n.(type) {
	case Let:
		in.env.Define(n.Name, in.eval(n.Value))
	case Print:
		fmt.Fprintln(in.out, Format(in.eval(n.Value)))
	case ExprStmt:
		in.eval(n.Value)
	case Block:
		in.block(n, NewEnv(in.env))
	case If:
		if truthy(in.eval(n.Cond)) {
			in.exec(n.Then)
		} else if n.Else != nil {
			in.exec(n.Else)
		}
	case While:
		for !in.returning && truthy(in.eval(n.Cond)) {
			in.exec(n.Body)
		}
	case Fn:
		in.env.Define(n.Name, &Function{n, in.env})
	case Return:
		in.result = in.eval(n.Value)
		in.returning = true
	}
}

// block does the statements of b inside scope, then goes back to the old scope.
func (in *Interp) block(b Block, scope *Env) {
	old := in.env
	in.env = scope
	for _, s := range b.Body {
		in.exec(s)
		if in.returning {
			break
		}
	}
	in.env = old
}

// eval works out the value of one expression.
func (in *Interp) eval(n Node) any {
	switch n := n.(type) {
	case Literal:
		return n.Value
	case Var:
		return in.env.Get(n.Name)
	case Assign:
		value := in.eval(n.Value)
		in.env.Set(n.Name, value)
		return value
	case Unary:
		right := in.eval(n.Right)
		if n.Op.Kind == "!" {
			return !truthy(right)
		}
		return -number(n.Op, right)
	case Binary:
		return in.binary(n)
	case Call:
		return in.call(n)
	}
	panic(fmt.Sprintf("eval: unknown node %T", n))
}

func (in *Interp) binary(n Binary) any {
	left := in.eval(n.Left)

	// "and" and "or" may finish without looking at the right side.
	switch n.Op.Kind {
	case "and":
		if !truthy(left) {
			return left
		}
		return in.eval(n.Right)
	case "or":
		if truthy(left) {
			return left
		}
		return in.eval(n.Right)
	}

	right := in.eval(n.Right)
	switch n.Op.Kind {
	case "==":
		return left == right
	case "!=":
		return left != right
	case "+":
		l, leftIsText := left.(string)
		r, rightIsText := right.(string)
		if leftIsText || rightIsText {
			if !leftIsText {
				l = Format(left)
			}
			if !rightIsText {
				r = Format(right)
			}
			return l + r
		}
	}

	l, r := number(n.Op, left), number(n.Op, right)
	switch n.Op.Kind {
	case "+":
		return l + r
	case "-":
		return l - r
	case "*":
		return l * r
	case "/", "%":
		if r == 0 {
			fail(n.Op.Line, "can't divide by zero")
		}
		if n.Op.Kind == "/" {
			return l / r
		}
		return math.Mod(l, r)
	case "<":
		return l < r
	case "<=":
		return l <= r
	case ">":
		return l > r
	case ">=":
		return l >= r
	}
	panic("binary: unknown operator " + n.Op.Text)
}

// truthy: only false and nil count as false.
func truthy(v any) bool { return v != nil && v != false }

// number checks that a value is a number before we do maths with it.
func number(op Token, v any) float64 {
	n, ok := v.(float64)
	if !ok {
		fail(op.Line, "%s needs numbers, but got %s", op.Text, Format(v))
	}
	return n
}
