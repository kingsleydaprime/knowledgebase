use crate::ast::Stmt;
use crate::lexer::lex;
use crate::parser::parse;

fn tree(source: &str) -> String {
    match &parse(lex(source).unwrap()).unwrap()[0] {
        Stmt::Expr(expr) => expr.to_string(),
        other => panic!("not an expression: {other:?}"),
    }
}

#[test]
fn trees() {
    assert_eq!(tree("1 + 2 * 3;"), "(+ 1 (* 2 3))");
    assert_eq!(tree("(1 + 2) * 3;"), "(* (+ 1 2) 3)");
    assert_eq!(tree("10 - 3 - 2;"), "(- (- 10 3) 2)");
    assert_eq!(tree("-2 + 5;"), "(+ (- 2) 5)");
    assert_eq!(tree("a = b = 3;"), "(= a (= b 3))");
    assert_eq!(
        tree("n < 2 or n == 5 and ok;"),
        "(or (< n 2) (and (== n 5) ok))"
    );
}

#[test]
fn mistakes() {
    let message = |source| parse(lex(source).unwrap()).unwrap_err().to_string();
    assert_eq!(
        message("let price = 5\nprint price;"),
        "line 2: expected ; but found print"
    );
    assert_eq!(
        message("print 2 +"),
        "line 1: the program stopped where I expected a value"
    );
    assert_eq!(
        message("2 = 5;"),
        "line 1: only a name can go on the left of ="
    );
    assert_eq!(
        message("{ print 1;"),
        "line 1: expected } but found end of file"
    );
}
