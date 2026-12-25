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
    ];
    for (source, want) in tests {
        assert_eq!(mistake(source), want, "{source}");
    }
}
