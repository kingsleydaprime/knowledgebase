use std::collections::HashMap;

use crate::ast::{Expr, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// Reads the whole tree before it runs, and refuses it if the types don't fit.
pub struct Checker {
    /// The names we have seen, with their types: one map for each open block.
    scopes: Vec<HashMap<String, Type>>,
}

/// Checks a whole program.
pub fn check(program: &[Stmt]) -> Result<(), Error> {
    let mut checker = Checker {
        scopes: vec![HashMap::new()],
    };
    checker.statements(program)
}

impl Checker {
    fn statements(&mut self, statements: &[Stmt]) -> Result<(), Error> {
        for statement in statements {
            self.statement(statement)?;
        }
        Ok(())
    }

    fn statement(&mut self, statement: &Stmt) -> Result<(), Error> {
        match statement {
            Stmt::Let {
                name,
                ty,
                value,
                line,
            } => {
                let got = self.expr(value)?;
                if let Some(wanted) = ty {
                    fits(name, wanted, &got, *line)?;
                }
                self.define(name, got, *line)
            }
            Stmt::Print(value) | Stmt::Expr(value) | Stmt::Return(value) => {
                self.expr(value)?;
                Ok(())
            }
            Stmt::Block(body) => {
                self.scopes.push(HashMap::new());
                self.statements(body)?;
                self.scopes.pop();
                Ok(())
            }
            Stmt::If {
                cond,
                then,
                otherwise,
                line,
            } => {
                let got = self.expr(cond)?;
                need("if", Type::Bool, &got, *line)?;
                self.statement(then)?;
                match otherwise {
                    Some(otherwise) => self.statement(otherwise),
                    None => Ok(()),
                }
            }
            Stmt::While { cond, body, line } => {
                let got = self.expr(cond)?;
                need("while", Type::Bool, &got, *line)?;
                self.statement(body)
            }
            Stmt::Fn(function) => fail(function.line, "I can't check functions yet"),
        }
    }

    /// Works out the type of an expression, without working out its value.
    fn expr(&mut self, expr: &Expr) -> Result<Type, Error> {
        match expr {
            Expr::Literal(value) => Ok(match value {
                Value::Nil => Type::Nil,
                Value::Bool(_) => Type::Bool,
                Value::Number(_) => Type::Number,
                Value::Text(_) => Type::Text,
                Value::Function(..) => unreachable!("the parser never makes this"),
            }),
            Expr::Var { name, line } => self.find(name, *line),
            Expr::Assign { name, value, line } => {
                let got = self.expr(value)?;
                let wanted = self.find(name, *line)?;
                fits(name, &wanted, &got, *line)?;
                Ok(wanted)
            }
            Expr::Unary { op, right, line } => {
                let wanted = if *op == "!" { Type::Bool } else { Type::Number };
                let got = self.expr(right)?;
                need(op, wanted, &got, *line)
            }
            Expr::Binary {
                left,
                op,
                right,
                line,
            } => {
                let (left, right) = (self.expr(left)?, self.expr(right)?);
                binary(&left, op, &right, *line)
            }
            Expr::Call { line, .. } => fail(*line, "I can't check functions yet"),
        }
    }

    /// Makes a new name in the innermost scope.
    fn define(&mut self, name: &str, ty: Type, line: usize) -> Result<(), Error> {
        let scope = self.scopes.last_mut().expect("there is always one scope");
        if scope.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        scope.insert(name.to_string(), ty);
        Ok(())
    }

    /// Finds the type of a name, here or further out.
    fn find(&self, name: &str, line: usize) -> Result<Type, Error> {
        for scope in self.scopes.iter().rev() {
            if let Some(ty) = scope.get(name) {
                return Ok(ty.clone());
            }
        }
        fail(line, format!("I don't know the name {name}"))
    }
}

/// The type an operator gives, if it can work with these two sides.
fn binary(left: &Type, op: &str, right: &Type, line: usize) -> Result<Type, Error> {
    match (op, left, right) {
        ("==" | "!=", _, _) if left == right => Ok(Type::Bool),
        ("==" | "!=", _, _) => fail(
            line,
            format!("{op} needs the same type on both sides, but got {left} and {right}"),
        ),
        ("+", Type::Text, other) | ("+", other, Type::Text) => match other {
            Type::Text | Type::Number | Type::Bool => Ok(Type::Text),
            _ => fail(line, format!("+ can't join text and {other}")),
        },
        ("and" | "or", _, _) => {
            need(op, Type::Bool, left, line)?;
            need(op, Type::Bool, right, line)
        }
        _ => {
            need(op, Type::Number, left, line)?;
            need(op, Type::Number, right, line)?;
            match op {
                "<" | "<=" | ">" | ">=" => Ok(Type::Bool),
                _ => Ok(Type::Number),
            }
        }
    }
}

/// Something that only works with one type.
fn need(what: &str, wanted: Type, got: &Type, line: usize) -> Result<Type, Error> {
    if wanted == *got {
        return Ok(wanted);
    }
    fail(line, format!("{what} needs {wanted}, but got {got}"))
}

/// A name keeps the type it was made with.
fn fits(name: &str, wanted: &Type, got: &Type, line: usize) -> Result<(), Error> {
    if wanted == got {
        return Ok(());
    }
    fail(line, format!("{name} holds {wanted}, but got {got}"))
}
