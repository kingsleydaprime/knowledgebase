package main

// Env is one scope: the names made inside it, and the scope around it.
type Env struct {
	names  map[string]any
	parent *Env
}

func NewEnv(parent *Env) *Env {
	return &Env{names: map[string]any{}, parent: parent}
}

// find walks outwards until it meets the scope that holds the name.
func (e *Env) find(name Token) *Env {
	for scope := e; scope != nil; scope = scope.parent {
		if _, ok := scope.names[name.Text]; ok {
			return scope
		}
	}
	fail(name.Line, "I don't know the name %s", name.Text)
	return nil
}

// Define makes a new name in this scope.
func (e *Env) Define(name Token, value any) {
	if _, ok := e.names[name.Text]; ok {
		fail(name.Line, "%s already exists here", name.Text)
	}
	e.names[name.Text] = value
}

func (e *Env) Get(name Token) any        { return e.find(name).names[name.Text] }
func (e *Env) Set(name Token, value any) { e.find(name).names[name.Text] = value }
