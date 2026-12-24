use std::io::Write;

use crate::ast::{Expr, Stmt};
use crate::env::Env;
use crate::error::{Error, fail};
use crate::value::Value;

/// Runs a tree, and sends what it prints to out.
pub struct Interp<W: Write> {
    out: W,
}

impl<W: Write> Interp<W> {
    pub fn new(out: W) -> Self {
        Interp { out }
    }

    /// Does statements in order.
    pub fn run(&mut self, statements: &[Stmt], env: &Env) -> Result<(), Error> {
        for statement in statements {
            self.exec(statement, env)?;
        }
        Ok(())
    }

    /// Does one statement.
    fn exec(&mut self, statement: &Stmt, env: &Env) -> Result<(), Error> {
        match statement {
            Stmt::Let { name, value, line } => {
                let value = self.eval(value, env)?;
                env.define(name, value, *line)?;
            }
            Stmt::Print(value) => {
                let value = self.eval(value, env)?;
                writeln!(self.out, "{value}").expect("could not write the output");
            }
            Stmt::Expr(value) => {
                self.eval(value, env)?;
            }
            Stmt::Block(body) => return self.run(body, &Env::new(Some(env.clone()))),
            Stmt::If {
                cond,
                then,
                otherwise,
            } => {
                if self.eval(cond, env)?.truthy() {
                    return self.exec(then, env);
                } else if let Some(otherwise) = otherwise {
                    return self.exec(otherwise, env);
                }
            }
            Stmt::While { cond, body } => {
                while self.eval(cond, env)?.truthy() {
                    self.exec(body, env)?;
                }
            }
        }
        Ok(())
    }

    /// Works out the value of one expression.
    fn eval(&mut self, expr: &Expr, env: &Env) -> Result<Value, Error> {
        match expr {
            Expr::Literal(value) => Ok(value.clone()),
            Expr::Var { name, line } => env.get(name, *line),
            Expr::Assign { name, value, line } => {
                let value = self.eval(value, env)?;
                env.set(name, value.clone(), *line)?;
                Ok(value)
            }
            Expr::Unary { op, right, line } => {
                let right = self.eval(right, env)?;
                match *op {
                    "!" => Ok(Value::Bool(!right.truthy())),
                    _ => Ok(Value::Number(-number(op, &right, *line)?)),
                }
            }
            Expr::Binary {
                left,
                op,
                right,
                line,
            } => {
                let left = self.eval(left, env)?;
                // "and" and "or" may finish without looking at the right side.
                match *op {
                    "and" if !left.truthy() => return Ok(left),
                    "or" if left.truthy() => return Ok(left),
                    _ => {}
                }
                let right = self.eval(right, env)?;
                binary(left, op, right, *line)
            }
        }
    }
}

/// Every operator except the early exits of "and" and "or".
fn binary(left: Value, op: &str, right: Value, line: usize) -> Result<Value, Error> {
    match (op, &left, &right) {
        ("and" | "or", _, _) => return Ok(right),
        ("==", _, _) => return Ok(Value::Bool(left == right)),
        ("!=", _, _) => return Ok(Value::Bool(left != right)),
        ("+", Value::Text(_), _) | ("+", _, Value::Text(_)) => {
            return Ok(Value::Text(format!("{left}{right}").into()));
        }
        _ => {}
    }

    let (l, r) = (number(op, &left, line)?, number(op, &right, line)?);
    Ok(match op {
        "+" => Value::Number(l + r),
        "-" => Value::Number(l - r),
        "*" => Value::Number(l * r),
        "/" | "%" if r == 0.0 => return fail(line, "can't divide by zero"),
        "/" => Value::Number(l / r),
        "%" => Value::Number(l % r),
        "<" => Value::Bool(l < r),
        "<=" => Value::Bool(l <= r),
        ">" => Value::Bool(l > r),
        ">=" => Value::Bool(l >= r),
        _ => unreachable!("unknown operator {op}"),
    })
}

/// Checks that a value is a number before we do maths with it.
fn number(op: &str, value: &Value, line: usize) -> Result<f64, Error> {
    match value {
        Value::Number(n) => Ok(*n),
        other => fail(line, format!("{op} needs numbers, but got {other}")),
    }
}
