mod error;
mod lexer;
#[cfg(test)]
mod tests;
mod token;

use std::{env, fs, process};

/// Prints what we understand so far.
fn show(source: &str) -> Result<(), error::Error> {
    for token in lexer::lex(source)? {
        println!("line {}  {:?}", token.line, token.kind);
    }
    Ok(())
}

fn main() {
    let Some(path) = env::args().nth(1) else {
        eprintln!("usage: cargo run program.suya");
        process::exit(2);
    };
    let source = fs::read_to_string(&path).unwrap_or_else(|problem| {
        eprintln!("{path}: {problem}");
        process::exit(1);
    });
    if let Err(mistake) = show(&source) {
        eprintln!("{mistake}");
        process::exit(1);
    }
}
