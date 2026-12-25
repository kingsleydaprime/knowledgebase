package main

import "fmt"

// Error is a mistake in the user's program, with the line it is on.
type Error struct {
	Line int
	Msg  string
}

func (e *Error) Error() string {
	return fmt.Sprintf("line %d: %s", e.Line, e.Msg)
}

// fail stops everything and reports a mistake in the user's program.
func fail(line int, format string, args ...any) {
	panic(&Error{line, fmt.Sprintf(format, args...)})
}

// guard runs work, and turns a call to fail into an ordinary Go error.
func guard(work func()) (err error) {
	defer func() {
		switch r := recover().(type) {
		case nil:
		case *Error:
			err = r
		default:
			panic(r) // a bug in our own Go code: don't hide it
		}
	}()
	work()
	return nil
}
