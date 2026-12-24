use crate::ast::{Expr, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// Reads a whole program before it runs, and refuses it if the types don't fit.
pub fn check(program: &[Stmt]) -> Result<(), Error> {
    for part in program {
        statement(part)?;
    }
    Ok(())
}

fn statement(part: &Stmt) -> Result<(), Error> {
    match part {
        Stmt::Print(value) | Stmt::Expr(value) | Stmt::Return(value) => {
            expr(value)?;
            Ok(())
        }
        Stmt::Block(body) => check(body),
        Stmt::If {
            cond,
            then,
            otherwise,
        } => {
            expr(cond)?;
            statement(then)?;
            match otherwise {
                Some(otherwise) => statement(otherwise),
                None => Ok(()),
            }
        }
        Stmt::While { cond, body } => {
            expr(cond)?;
            statement(body)
        }
        Stmt::Let { line, .. } => fail(*line, "I can't check names yet"),
        Stmt::Fn(function) => fail(function.line, "I can't check functions yet"),
    }
}

/// Works out the type of an expression, without working out its value.
fn expr(part: &Expr) -> Result<Type, Error> {
    match part {
        Expr::Literal(value) => Ok(match value {
            Value::Nil => Type::Nil,
            Value::Bool(_) => Type::Bool,
            Value::Number(_) => Type::Number,
            Value::Text(_) => Type::Text,
            Value::Function(..) => unreachable!("the parser never makes this"),
        }),
        Expr::Unary { op, right, line } => {
            let wanted = if *op == "!" { Type::Bool } else { Type::Number };
            let got = expr(right)?;
            need(op, wanted, &got, *line)
        }
        Expr::Binary {
            left,
            op,
            right,
            line,
        } => {
            let (left, right) = (expr(left)?, expr(right)?);
            binary(&left, op, &right, *line)
        }
        Expr::Var { line, .. } | Expr::Assign { line, .. } => {
            fail(*line, "I can't check names yet")
        }
        Expr::Call { line, .. } => fail(*line, "I can't check functions yet"),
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
