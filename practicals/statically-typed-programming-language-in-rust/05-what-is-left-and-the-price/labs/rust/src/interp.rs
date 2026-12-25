use std::io::Write;

use crate::ast::{Expr, Stmt};
use crate::env::Env;
use crate::error::{Error, fail};
use crate::value::Value;

const MAX_DEPTH: usize = 1000;

/// What a statement tells the code around it to do next.
pub enum Flow {
    Next,
    Return(Value),
}

/// Runs a tree, and sends what it prints to out.
pub struct Interp<W: Write> {
    out: W,
    depth: usize,
}

impl<W: Write> Interp<W> {
    pub fn new(out: W) -> Self {
        Interp { out, depth: 0 }
    }

    /// Does statements in order, and stops early at a return.
    pub fn run(&mut self, statements: &[Stmt], env: &Env) -> Result<Flow, Error> {
        for statement in statements {
            if let Flow::Return(value) = self.exec(statement, env)? {
                return Ok(Flow::Return(value));
            }
        }
        Ok(Flow::Next)
    }

    /// Does one statement.
    fn exec(&mut self, statement: &Stmt, env: &Env) -> Result<Flow, Error> {
        match statement {
            Stmt::Let { name, value, .. } => {
                let value = self.eval(value, env)?;
                env.define(name, value);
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
                ..
            } => {
                if self.eval(cond, env)?.bool() {
                    return self.exec(then, env);
                } else if let Some(otherwise) = otherwise {
                    return self.exec(otherwise, env);
                }
            }
            Stmt::While { cond, body, .. } => {
                while self.eval(cond, env)?.bool() {
                    if let Flow::Return(value) = self.exec(body, env)? {
                        return Ok(Flow::Return(value));
                    }
                }
            }
            Stmt::Fn(function) => {
                let value = Value::Function(function.clone(), env.clone());
                env.define(&function.name, value);
            }
            Stmt::Return { value, .. } => return Ok(Flow::Return(self.eval(value, env)?)),
        }
        Ok(Flow::Next)
    }

    /// Works out the value of one expression.
    fn eval(&mut self, expr: &Expr, env: &Env) -> Result<Value, Error> {
        match expr {
            Expr::Literal(value) => Ok(value.clone()),
            Expr::Var { name, .. } => Ok(env.get(name)),
            Expr::Assign { name, value, .. } => {
                let value = self.eval(value, env)?;
                env.set(name, value.clone());
                Ok(value)
            }
            Expr::Unary { op, right, .. } => {
                let right = self.eval(right, env)?;
                match *op {
                    "!" => Ok(Value::Bool(!right.bool())),
                    _ => Ok(Value::Number(-right.number())),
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
                    "and" if !left.bool() => return Ok(left),
                    "or" if left.bool() => return Ok(left),
                    _ => {}
                }
                let right = self.eval(right, env)?;
                binary(left, op, right, *line)
            }
            Expr::Call {
                function,
                args,
                line,
            } => self.call(function, args, *line, env),
        }
    }

    fn call(
        &mut self,
        callee: &Expr,
        args: &[Expr],
        line: usize,
        env: &Env,
    ) -> Result<Value, Error> {
        let Value::Function(function, home) = self.eval(callee, env)? else {
            unreachable!("the checker let a call through");
        };

        let scope = Env::new(Some(home));
        for (param, arg) in function.params.iter().zip(args) {
            let value = self.eval(arg, env)?;
            scope.define(&param.name, value);
        }

        if self.depth == MAX_DEPTH {
            let name = &function.name;
            return fail(line, format!("{name} called itself too many times"));
        }
        self.depth += 1;
        let flow = self.run(&function.body, &scope)?;
        self.depth -= 1;

        match flow {
            Flow::Return(value) => Ok(value),
            Flow::Next => Ok(Value::Nil),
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

    let (l, r) = (left.number(), right.number());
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
