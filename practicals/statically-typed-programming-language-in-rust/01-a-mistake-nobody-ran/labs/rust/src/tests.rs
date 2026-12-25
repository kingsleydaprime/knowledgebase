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
    ];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        assert_eq!(suya(&source), (String::new(), want.to_string()), "{source}");
    }
}

/// The checker can't see these coming, so "open" is already printed.
#[test]
fn stopped_while_running() {
    let tests = [("print 1 / 0;", "line 1: can't divide by zero")];
    for (source, want) in tests {
        let source = format!("print \"open\"; {source}");
        let got = ("open".to_string(), want.to_string());
        assert_eq!(suya(&source), got, "{source}");
    }
}
