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

use std::io::{self, LineWriter, Write};
use wasm_bindgen::prelude::*;

/// Takes source code all the way to its output.
fn run(source: &str, out: impl Write) -> Result<(), error::Error> {
    let program = parser::parse(lexer::lex(source)?)?;
    interp::Interp::new(out).run(&program, &env::Env::new(None))?;
    Ok(())
}

/// JavaScript must lend us this function.
#[wasm_bindgen]
extern "C" {
    fn show(text: &str);
}

/// A place to write to, like the terminal. Everything goes to show.
struct Page;

impl Write for Page {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        show(&String::from_utf8_lossy(bytes));
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

/// Runs a Suya program. A mistake in it becomes a JavaScript error.
#[wasm_bindgen]
pub fn play(source: &str) -> Result<(), JsError> {
    run(source, LineWriter::new(Page)).map_err(|mistake| JsError::new(&mistake.to_string()))
}
