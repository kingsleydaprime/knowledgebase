use crate::run;

/// Runs a program. Gives back what it printed, and the mistake that stopped it.
fn suya(source: &str) -> (String, String) {
    let mut out = Vec::new();
    let mistake = match run(source, &mut out) {
        Ok(()) => String::new(),
        Err(mistake) => mistake.to_string(),
    };
    let printed = String::from_utf8(out).unwrap().trim().to_string();
    (printed, mistake)
}

#[test]
fn programs() {
    let tests = [
        ("print 1 + 2 * 3;", "7"),
        ("print \"₦\" + 1500 * 2;", "₦3000"),
        ("print false and 1 / 0 == 0;", "false"),
        ("print 100000; print 3000.0;", "100000\n3000"),
        ("print \"open: \" + true;", "open: true"),
        ("let a = 1; { let a = 2; print a; } print a;", "2\n1"),
        ("let a = 1; { a = 2; } print a;", "2"),
        ("let price: number = 1500; print price;", "1500"),
        (
            "let x = 1; { let x = \"rice\"; print x; } print x;",
            "rice\n1",
        ),
        ("fn f() {} print f(); print f;", "nil\n<fn f>"),
        (
            "fn f(): number { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();",
            "3",
        ),
        (
            "fn fib(n: number): number { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);",
            "6765",
        ),
        (
            "let x = \"outside\"; fn show() { print x; }\nfn go() { let x = \"inside\"; show(); } go();",
            "outside",
        ),
        (
            "fn size(n: number): text { if n > 5 { return \"big\"; } else { return \"small\"; } }\nprint size(9);",
            "big",
        ),
        (
            "fn make(): fn(): number { let n = 0; fn up(): number { n = n + 1; return n; } return up; }\nlet a = make(); let b = make(); a(); a(); print a(); print b();",
            "3\n1",
        ),
        (
            "fn twice(f: fn(number): number, n: number): number { return f(f(n)); }\nfn add(n: number): number { return n + 5; } print twice(add, 1);",
            "11",
        ),
        (
            "let x = 1; { let x = x + 1; fn f() { print x; } f(); }",
            "2",
        ),
    ];
    for (source, want) in tests {
        assert_eq!(suya(source), (want.to_string(), String::new()), "{source}");
    }
}

/// Each program starts with a print. Nothing may come out of it.
#[test]
fn refused_before_running() {
    let tests = [
        (
            "print \"rice\" * 2;",
            "line 1: * needs number, but got text",
        ),
        (
            "if 1 > 2 { print \"rice\" * 2; }",
            "line 1: * needs number, but got text",
        ),
        ("print -true;", "line 1: - needs number, but got bool"),
        ("print !0;", "line 1: ! needs bool, but got number"),
        (
            "print 1 and true;",
            "line 1: and needs bool, but got number",
        ),
        ("print true + 1;", "line 1: + needs number, but got bool"),
        (
            "print 1 == true;",
            "line 1: == needs the same type on both sides, but got number and bool",
        ),
        ("print \"₦\" + nil;", "line 1: + can't join text and nil"),
        ("let a = 1;\nprint b;", "line 2: I don't know the name b"),
        ("let a = 1; let a = 2;", "line 1: a already exists here"),
        (
            "let price = 5\nprint price;",
            "line 2: expected ; but found print",
        ),
        ("let b = @;", "line 1: I don't know the character '@'"),
        (
            "let price: number = \"free\";",
            "line 1: price holds number, but got text",
        ),
        (
            "let price = 5; price = \"free\";",
            "line 1: price holds number, but got text",
        ),
        (
            "let price: number = nil;",
            "line 1: price holds number, but got nil",
        ),
        (
            "let price: money = 5;",
            "line 1: I don't know the type money",
        ),
        ("if 1 { print 2; }", "line 1: if needs bool, but got number"),
        ("while \"yes\" {}", "line 1: while needs bool, but got text"),
        (
            "fn f(a: number) {}\nf();",
            "line 2: f needs 1 values, but got 0",
        ),
        ("fn f(a) {}", "line 1: expected : but found )"),
        (
            "fn f(a: number) {} f(\"rice\");",
            "line 1: f needs number for value 1, but got text",
        ),
        (
            "fn f(): number { return \"rice\"; }",
            "line 1: f gives back number, but this return has text",
        ),
        (
            "fn f() { return 1; }",
            "line 1: f gives back nil, but this return has number",
        ),
        (
            "fn f(n: number): number { if n > 1 { return n; } }",
            "line 1: f gives back number, but it can end without a return",
        ),
        (
            "fn f(n: number): number { while n > 1 { return n; } }",
            "line 1: f gives back number, but it can end without a return",
        ),
        ("return 1;", "line 1: return only works inside a function"),
        (
            "fn f() {} print \"₦\" + f();",
            "line 1: + can't join text and nil",
        ),
        (
            "let a = 1; a();",
            "line 1: only functions can be called, but this is number",
        ),
        (
            "fn f(n: number) {} let g: fn(text) = f;",
            "line 1: g holds fn(text), but got fn(number)",
        ),
        (
            "let x = 1;\n{ fn f(): number { return x * 2; } let x = \"rice\"; print f(); }",
            "line 2: a function here already uses the x from outside",
        ),
        (
            "let x = 1; { { fn f() { print x; } f(); } let x = 2; }",
            "line 1: a function here already uses the x from outside",
        ),
    ];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        assert_eq!(suya(&source), (String::new(), want.to_string()), "{source}");
    }
}

/// The checker can't see these coming, so "open" is already printed.
#[test]
fn stopped_while_running() {
    let tests = [
        ("print 1 / 0;", "line 1: can't divide by zero"),
        (
            "fn f() { return f(); } f();",
            "line 1: f called itself too many times",
        ),
    ];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        let got = ("open".to_string(), want.to_string());
        assert_eq!(suya(&source), got, "{source}");
    }
}

/// Nothing would go wrong in these, but the checker can't know that.
#[test]
fn correct_but_refused() {
    let tests = [
        (
            "if false { print \"rice\" * 2; } print \"fine\";",
            "line 1: * needs number, but got text",
        ),
        (
            "let price = nil; price = 1500; print price;",
            "line 1: price holds nil, but got number",
        ),
        (
            "fn same(x: number): number { return x; } print same(\"rice\");",
            "line 1: same needs number for value 1, but got text",
        ),
        (
            "fn even(n: number): bool { if n == 0 { return true; } return odd(n - 1); }\nfn odd(n: number): bool { if n == 0 { return false; } return even(n - 1); }\nprint even(10);",
            "line 1: I don't know the name odd",
        ),
        (
            "fn sign(n: number): text { if n < 0 { return \"-\"; } if n >= 0 { return \"+\"; } }\nprint sign(5);",
            "line 1: sign gives back text, but it can end without a return",
        ),
    ];
    for (source, want) in tests {
        assert_eq!(suya(source), (String::new(), want.to_string()), "{source}");
    }
}
