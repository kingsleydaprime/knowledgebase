use crate::lexer::lex;
use crate::token::Kind::{self, *};

fn kinds(source: &str) -> Vec<Kind> {
    lex(source)
        .unwrap()
        .into_iter()
        .map(|token| token.kind)
        .collect()
}

fn name(text: &str) -> Kind {
    Name(text.to_string())
}

#[test]
fn words() {
    let line = [
        Word("let"),
        name("x"),
        Word("="),
        Number(5.0),
        Word(";"),
        End,
    ];
    assert_eq!(kinds("let x = 5;"), line);
    assert_eq!(kinds("letter"), [name("letter"), End]); // one name, not let + ter
    assert_eq!(kinds("a<=b"), [name("a"), Word("<="), name("b"), End]);
    assert_eq!(kinds("1.5 # a comment"), [Number(1.5), End]);
    assert_eq!(
        kinds("\"jollof rice\""),
        [Text("jollof rice".to_string()), End]
    );
    assert_eq!(kinds("ẹja"), [name("ẹja"), End]); // Yoruba names work
}

#[test]
fn mistakes() {
    let message = |source| lex(source).unwrap_err().to_string();
    assert_eq!(
        message("let a = 1;\nlet b = @;"),
        "line 2: I don't know the character '@'"
    );
    assert_eq!(
        message("print \"rice;"),
        "line 1: this text has no closing quote"
    );
}
