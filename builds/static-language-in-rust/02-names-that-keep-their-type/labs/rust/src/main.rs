mod ast;
mod check;
mod env;
mod error;
mod interp;
mod lexer;
mod parser;
#[cfg(test)]
mod tests;
mod token;
mod types;
mod value;

use std::io::Write;
use std::{env as system, fs, process, thread};

/// Room for 1,000 Suya calls inside each other. Rust threads get 2 MB unless we ask.
const STACK: usize = 64 * 1024 * 1024;

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write + Send) -> Result<(), error::Error> {
    let work = || {
        let program = parser::parse(lexer::lex(source)?)?;
        check::check(&program)?;
        interp::Interp::new(out).run(&program, &env::Env::new(None))?;
        Ok(())
    };
    thread::scope(|scope| {
        let builder = thread::Builder::new().stack_size(STACK);
        let worker = builder
            .spawn_scoped(scope, work)
            .expect("could not start a thread");
        worker.join().expect("the interpreter itself crashed")
    })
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
