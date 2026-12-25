mod ast;
mod env;
mod error;
mod interp;
mod lexer;
mod parser;
#[cfg(test)]
mod tests;
mod token;
mod value;

use std::io::Write;
use std::{env as system, fs, process};

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write) -> Result<(), error::Error> {
    let program = parser::parse(lexer::lex(source)?)?;
    interp::Interp::new(out).run(&program, &env::Env::new(None))?;
    Ok(())
}

fn main() {
    let Some(path) = system::args().nth(1) else {
        eprintln!("usage: cargo run program.suya");
        process::exit(2);
    };
    let source = fs::read_to_string(&path).unwrap_or_else(|problem| {
        eprintln!("{path}: {problem}");
        process::exit(1);
    });
    if let Err(mistake) = run(&source, std::io::stdout()) {
        eprintln!("{mistake}");
        process::exit(1);
    }
}
