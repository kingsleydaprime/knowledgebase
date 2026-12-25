/// What sort of word a token is. Some kinds carry their value with them.
#[derive(Debug, Clone, PartialEq)]
pub enum Kind {
    Number(f64),
    Text(String),
    Name(String),
    /// A keyword or a symbol, such as "let" or "+".
    Word(&'static str),
    End,
}

/// One word of the program, and the line it is on.
#[derive(Debug, Clone, PartialEq)]
pub struct Token {
    pub kind: Kind,
    pub line: usize,
}

pub const KEYWORDS: [&str; 12] = [
    "let", "print", "if", "else", "while", "fn", "return", "true", "false", "nil", "and", "or",
];

/// Longer symbols come first, so "<=" is tried before "<".
pub const SYMBOLS: [&str; 20] = [
    "==", "!=", "<=", ">=", "+", "-", "*", "/", "%", "(", ")", "<", ">", "=", "!", "{", "}", ",",
    ";", ":",
];
