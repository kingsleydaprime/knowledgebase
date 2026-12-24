package main

import (
	"fmt"
	"strconv"
	"strings"
)

// Node is any piece of the tree. The types below are all the pieces there are.
type Node any

// Expressions: pieces that have a value.

// Literal is a value written in the program: 5, "rice", true or nil.
type Literal struct{ Value any }

// Var is a name being read: price
type Var struct{ Name Token }

// Assign changes a name that already exists: price = 500
type Assign struct {
	Name  Token
	Value Node
}

// Unary has one side: -price
type Unary struct {
	Op    Token
	Right Node
}

// Binary has two sides: price * 2
type Binary struct {
	Left  Node
	Op    Token
	Right Node
}

// Statements: pieces that do something.

// Let makes a new name: let price = 500;
type Let struct {
	Name  Token
	Value Node
}

// Print shows a value: print price;
type Print struct{ Value Node }

// ExprStmt is an expression used as a statement: price = 500;
type ExprStmt struct{ Value Node }

// Block is a list of statements inside { }.
type Block struct{ Body []Node }

// If chooses. Else is nil when there is none.
type If struct{ Cond, Then, Else Node }

// While repeats Body for as long as Cond is true.
type While struct{ Cond, Body Node }

// Show writes a tree on one line, with brackets around each piece.
func Show(n Node) string {
	switch n := n.(type) {
	case Literal:
		if s, ok := n.Value.(string); ok {
			return fmt.Sprintf("%q", s)
		}
		return Format(n.Value)
	case Var:
		return n.Name.Text
	case Assign:
		return "(= " + n.Name.Text + " " + Show(n.Value) + ")"
	case Unary:
		return "(" + n.Op.Text + " " + Show(n.Right) + ")"
	case Binary:
		return "(" + n.Op.Text + " " + Show(n.Left) + " " + Show(n.Right) + ")"
	case Let:
		return "(let " + n.Name.Text + " " + Show(n.Value) + ")"
	case Print:
		return "(print " + Show(n.Value) + ")"
	case ExprStmt:
		return Show(n.Value)
	case Block:
		parts := []string{"block"}
		for _, s := range n.Body {
			parts = append(parts, Show(s))
		}
		return "(" + strings.Join(parts, " ") + ")"
	case If:
		if n.Else == nil {
			return "(if " + Show(n.Cond) + " " + Show(n.Then) + ")"
		}
		return "(if " + Show(n.Cond) + " " + Show(n.Then) + " " + Show(n.Else) + ")"
	case While:
		return "(while " + Show(n.Cond) + " " + Show(n.Body) + ")"
	}
	return fmt.Sprintf("(%T)", n)
}

// Format writes a value the way print shows it.
func Format(v any) string {
	switch v := v.(type) {
	case nil:
		return "nil"
	case float64:
		return strconv.FormatFloat(v, 'f', -1, 64)
	}
	return fmt.Sprint(v)
}
