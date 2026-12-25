package main

import (
	"fmt"
	"io"
	"os"
)

// run takes source code all the way to its output.
func run(source string, out io.Writer) error {
	return guard(func() {
		NewInterp(out).Run(Parse(Lex(source)))
	})
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: go run . program.suya")
		os.Exit(2)
	}
	source, err := os.ReadFile(os.Args[1])
	if err == nil {
		err = run(string(source), os.Stdout)
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
