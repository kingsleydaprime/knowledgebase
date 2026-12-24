use crate::error::{Error, fail};
use crate::token::{KEYWORDS, Kind, SYMBOLS, Token};

/// Cuts the source code into tokens.
pub fn lex(source: &str) -> Result<Vec<Token>, Error> {
    let mut tokens = Vec::new();
    let mut line = 1;
    let mut rest = source; // the part we haven't read yet

    while let Some(c) = rest.chars().next() {
        let (kind, length) = if c == '\n' {
            line += 1;
            rest = &rest[1..];
            continue;
        } else if c.is_whitespace() {
            rest = &rest[c.len_utf8()..];
            continue;
        } else if c == '#' {
            rest = &rest[rest.find('\n').unwrap_or(rest.len())..];
            continue;
        } else if c.is_ascii_digit() {
            let text = number_at_start(rest);
            (Kind::Number(text.parse().unwrap()), text.len())
        } else if c.is_alphabetic() || c == '_' {
            let text = take_while(rest, |c| {
                c.is_alphabetic() || c.is_ascii_digit() || c == '_'
            });
            match KEYWORDS.iter().find(|word| **word == text) {
                Some(word) => (Kind::Word(word), text.len()),
                None => (Kind::Name(text.to_string()), text.len()),
            }
        } else if c == '"' {
            let text = take_while(&rest[1..], |c| c != '"' && c != '\n');
            if !rest[1 + text.len()..].starts_with('"') {
                return fail(line, "this text has no closing quote");
            }
            (Kind::Text(text.to_string()), text.len() + 2)
        } else {
            match SYMBOLS.iter().find(|symbol| rest.starts_with(**symbol)) {
                Some(symbol) => (Kind::Word(symbol), symbol.len()),
                None => return fail(line, format!("I don't know the character '{c}'")),
            }
        };
        tokens.push(Token { kind, line });
        rest = &rest[length..];
    }
    tokens.push(Token {
        kind: Kind::End,
        line,
    });
    Ok(tokens)
}

/// The longest start of text where every character passes the test.
fn take_while(text: &str, test: impl Fn(char) -> bool) -> &str {
    let end = text.find(|c| !test(c)).unwrap_or(text.len());
    &text[..end]
}

/// Digits, and a decimal part if there is one: 12 or 1.5
fn number_at_start(text: &str) -> &str {
    let whole = take_while(text, |c| c.is_ascii_digit());
    if let Some(after) = text[whole.len()..].strip_prefix('.') {
        let part = take_while(after, |c| c.is_ascii_digit());
        if !part.is_empty() {
            return &text[..whole.len() + 1 + part.len()];
        }
    }
    whole
}
