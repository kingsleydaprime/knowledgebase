use crate::run;

fn output(source: &str) -> String {
    let mut out = Vec::new();
    run(source, &mut out).unwrap();
    String::from_utf8(out).unwrap().trim().to_string()
}

fn mistake(source: &str) -> String {
    run(source, Vec::new()).unwrap_err().to_string()
}

#[test]
fn programs() {
    let tests = [
        ("print 1 + 2 * 3;", "7"),
        ("print \"₦\" + 1500 * 2;", "₦3000"),
        ("let a = 1; { let a = 2; print a; } print a;", "2\n1"),
        ("let a = 1; { a = 2; } print a;", "2"),
        ("print false and 1 / 0;", "false"),
        ("fn f() {} print f(); print f;", "nil\n<fn f>"),
        (
            "fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();",
            "3",
        ),
        (
            "fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);",
            "6765",
        ),
        (
            "fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
          let a = make(); let b = make(); a(); a(); print a(); print b();",
            "3\n1",
        ),
        (
            "let x = \"outside\"; fn show() { print x; }
          fn go() { let x = \"inside\"; show(); } go();",
            "outside",
        ),
    ];
    for (source, want) in tests {
        assert_eq!(output(source), want, "{source}");
    }
}

#[test]
fn mistakes() {
    let tests = [
        ("let a = 1;\nprint b;", "line 2: I don't know the name b"),
        ("let a = 1; let a = 2;", "line 1: a already exists here"),
        ("print 1 / 0;", "line 1: can't divide by zero"),
        (
            "print \"rice\" * 2;",
            "line 1: * needs numbers, but got rice",
        ),
        (
            "let price = 5\nprint price;",
            "line 2: expected ; but found print",
        ),
        ("let b = @;", "line 1: I don't know the character '@'"),
        ("fn f(a) {}\nf();", "line 2: f needs 1 values, but got 0"),
        (
            "fn f() { return f(); } f();",
            "line 1: f called itself too many times",
        ),
    ];
    for (source, want) in tests {
        assert_eq!(mistake(source), want, "{source}");
    }
}
