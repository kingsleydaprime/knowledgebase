use std::rc::Rc;

use crate::ast::{Expr, Function, Param, Stmt};
use crate::error::{Error, fail};
use crate::token::{Kind, Token};
use crate::types::Type;
use crate::value::Value;

/// Walks along the tokens and builds the tree.
pub struct Parser {
    tokens: Vec<Token>,
    pos: usize,
}

/// Turns tokens into a list of statements.
pub fn parse(tokens: Vec<Token>) -> Result<Vec<Stmt>, Error> {
    let mut parser = Parser { tokens, pos: 0 };
    let mut program = Vec::new();
    while parser.peek().kind != Kind::End {
        program.push(parser.statement()?);
    }
    Ok(program)
}

impl Parser {
    // Small helpers do all the walking.

    fn peek(&self) -> &Token {
        &self.tokens[self.pos]
    }

    fn next(&mut self) -> Token {
        let token = self.peek().clone();
        if token.kind != Kind::End {
            self.pos += 1;
        }
        token
    }

    fn sees(&self, word: &str) -> bool {
        matches!(self.peek().kind, Kind::Word(w) if w == word)
    }

    fn matches(&mut self, word: &str) -> bool {
        let found = self.sees(word);
        if found {
            self.next();
        }
        found
    }

    fn expect(&mut self, word: &str) -> Result<(), Error> {
        if self.matches(word) {
            return Ok(());
        }
        self.wanted(word)
    }

    fn name(&mut self) -> Result<String, Error> {
        if let Kind::Name(name) = &self.peek().kind {
            let name = name.clone();
            self.next();
            return Ok(name);
        }
        self.wanted("a name")
    }

    fn wanted<T>(&self, what: &str) -> Result<T, Error> {
        let token = self.peek();
        let found = match &token.kind {
            Kind::Number(n) => n.to_string(),
            Kind::Text(text) | Kind::Name(text) => text.clone(),
            Kind::Word(word) => word.to_string(),
            Kind::End => "end of file".to_string(),
        };
        fail(token.line, format!("expected {what} but found {found}"))
    }

    // Statements.

    fn statement(&mut self) -> Result<Stmt, Error> {
        let line = self.peek().line;
        if self.matches("let") {
            let name = self.name()?;
            let ty = if self.matches(":") {
                Some(self.type_name()?)
            } else {
                None
            };
            self.expect("=")?;
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Let {
                name,
                ty,
                value,
                line,
            });
        }
        if self.matches("print") {
            let value = self.expression()?;
            self.expect(";")?;
            return Ok(Stmt::Print(value));
        }
        if self.matches("if") {
            let cond = self.expression()?;
            let then = Box::new(Stmt::Block(self.block()?));
            let otherwise = if !self.matches("else") {
                None
            } else if self.sees("if") {
                Some(Box::new(self.statement()?))
            } else {
                Some(Box::new(Stmt::Block(self.block()?)))
            };
            return Ok(Stmt::If {
                cond,
                then,
                otherwise,
                line,
            });
        }
        if self.matches("while") {
            let cond = self.expression()?;
            let body = Box::new(Stmt::Block(self.block()?));
            return Ok(Stmt::While { cond, body, line });
        }
        if self.matches("fn") {
            return self.function(line);
        }
        if self.matches("return") {
            let value = if self.sees(";") {
                Expr::Literal(Value::Nil)
            } else {
                self.expression()?
            };
            self.expect(";")?;
            return Ok(Stmt::Return { value, line });
        }
        if self.sees("{") {
            return Ok(Stmt::Block(self.block()?));
        }
        let value = self.expression()?;
        self.expect(";")?;
        Ok(Stmt::Expr(value))
    }

    fn block(&mut self) -> Result<Vec<Stmt>, Error> {
        self.expect("{")?;
        let mut body = Vec::new();
        while !self.sees("}") && self.peek().kind != Kind::End {
            body.push(self.statement()?);
        }
        self.expect("}")?;
        Ok(body)
    }

    fn function(&mut self, line: usize) -> Result<Stmt, Error> {
        let name = self.name()?;
        self.expect("(")?;
        let mut params = Vec::new();
        while !self.sees(")") {
            let name = self.name()?;
            self.expect(":")?;
            let ty = self.type_name()?;
            params.push(Param { name, ty });
            if !self.matches(",") {
                break;
            }
        }
        self.expect(")")?;
        let result = self.result()?;
        let body = self.block()?;
        Ok(Stmt::Fn(Rc::new(Function {
            name,
            params,
            result,
            body,
            line,
        })))
    }

    // Types.

    /// Reads a type: number, or fn(number, number): number
    fn type_name(&mut self) -> Result<Type, Error> {
        if self.matches("nil") {
            return Ok(Type::Nil);
        }
        if self.matches("fn") {
            self.expect("(")?;
            let mut params = Vec::new();
            while !self.sees(")") {
                params.push(self.type_name()?);
                if !self.matches(",") {
                    break;
                }
            }
            self.expect(")")?;
            return Ok(Type::Function(params, Box::new(self.result()?)));
        }
        let Kind::Name(name) = self.peek().kind.clone() else {
            return self.wanted("a type");
        };
        let line = self.next().line;
        match name.as_str() {
            "number" => Ok(Type::Number),
            "text" => Ok(Type::Text),
            "bool" => Ok(Type::Bool),
            _ => fail(line, format!("I don't know the type {name}")),
        }
    }

    /// What a function gives back. No type means nil.
    fn result(&mut self) -> Result<Type, Error> {
        if self.matches(":") {
            return self.type_name();
        }
        Ok(Type::Nil)
    }

    // Expressions.

    fn expression(&mut self) -> Result<Expr, Error> {
        let left = self.binary(1)?;
        let line = self.peek().line;
        if !self.matches("=") {
            return Ok(left);
        }
        match left {
            Expr::Var { name, .. } => {
                let value = Box::new(self.expression()?);
                Ok(Expr::Assign { name, value, line })
            }
            _ => fail(line, "only a name can go on the left of ="),
        }
    }

    /// Reads operators that are at least as strong as min.
    fn binary(&mut self, min: u8) -> Result<Expr, Error> {
        let mut left = self.unary()?;
        while let Kind::Word(op) = self.peek().kind {
            let strength = strength(op);
            if strength < min {
                break;
            }
            let line = self.next().line;
            let right = Box::new(self.binary(strength + 1)?);
            left = Expr::Binary {
                left: Box::new(left),
                op,
                right,
                line,
            };
        }
        Ok(left)
    }

    fn unary(&mut self) -> Result<Expr, Error> {
        if let Kind::Word(op @ ("-" | "!")) = self.peek().kind {
            let line = self.next().line;
            let right = Box::new(self.unary()?);
            return Ok(Expr::Unary { op, right, line });
        }
        self.call()
    }

    /// Reads a value, then any brackets after it: counter()()
    fn call(&mut self) -> Result<Expr, Error> {
        let mut value = self.primary()?;
        while self.sees("(") {
            let line = self.next().line;
            let mut args = Vec::new();
            while !self.sees(")") {
                args.push(self.expression()?);
                if !self.matches(",") {
                    break;
                }
            }
            self.expect(")")?;
            value = Expr::Call {
                function: Box::new(value),
                args,
                line,
            };
        }
        Ok(value)
    }

    fn primary(&mut self) -> Result<Expr, Error> {
        let Token { kind, line } = self.peek().clone();
        let expr = match kind {
            Kind::Number(n) => Expr::Literal(Value::Number(n)),
            Kind::Text(text) => Expr::Literal(Value::Text(text.into())),
            Kind::Name(name) => Expr::Var { name, line },
            Kind::Word("true") => Expr::Literal(Value::Bool(true)),
            Kind::Word("false") => Expr::Literal(Value::Bool(false)),
            Kind::Word("nil") => Expr::Literal(Value::Nil),
            Kind::Word("(") => {
                self.next();
                let inside = self.expression()?;
                self.expect(")")?;
                return Ok(inside);
            }
            Kind::End => return fail(line, "the program stopped where I expected a value"),
            Kind::Word(_) => return self.wanted("a value"),
        };
        self.next();
        Ok(expr)
    }
}

/// How tightly an operator holds the values beside it. 0 means "not one".
fn strength(op: &str) -> u8 {
    match op {
        "or" => 1,
        "and" => 2,
        "==" | "!=" => 3,
        "<" | "<=" | ">" | ">=" => 4,
        "+" | "-" => 5,
        "*" | "/" | "%" => 6,
        _ => 0,
    }
}
