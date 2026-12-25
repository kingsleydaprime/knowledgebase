use std::collections::{HashMap, HashSet};

use crate::ast::{Expr, Function, Stmt};
use crate::error::{Error, fail};
use crate::types::Type;
use crate::value::Value;

/// The names made in one block, with their types.
#[derive(Default)]
struct Scope {
    names: HashMap<String, Type>,
    /// Is this the inside of a function?
    function: bool,
    /// Names from further out that a function made in this block uses.
    borrowed: HashSet<String>,
}

/// Reads the whole tree before it runs, and refuses it if the types don't fit.
pub struct Checker {
    scopes: Vec<Scope>,
    /// The function we are inside, if any: its name, and what it gives back.
    inside: Option<(String, Type)>,
}

/// Checks a whole program.
pub fn check(program: &[Stmt]) -> Result<(), Error> {
    let mut checker = Checker {
        scopes: vec![Scope::default()],
        inside: None,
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
            Stmt::Print(value) | Stmt::Expr(value) => {
                self.expr(value)?;
                Ok(())
            }
            Stmt::Block(body) => {
                self.scopes.push(Scope::default());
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
            Stmt::Fn(function) => self.function(function),
            Stmt::Return { value, line } => {
                let got = self.expr(value)?;
                match &self.inside {
                    Some((_, wanted)) if got == *wanted => Ok(()),
                    Some((name, wanted)) => fail(
                        *line,
                        format!("{name} gives back {wanted}, but this return has {got}"),
                    ),
                    None => fail(*line, "return only works inside a function"),
                }
            }
        }
    }

    /// Checks a function once, where it is made. Nobody has to call it.
    fn function(&mut self, function: &Function) -> Result<(), Error> {
        let Function {
            name,
            params,
            result,
            body,
            line,
        } = function;
        let types = params.iter().map(|param| param.ty.clone()).collect();
        // The name comes first, so the body can call its own function.
        self.define(name, Type::Function(types, Box::new(result.clone())), *line)?;

        self.scopes.push(Scope {
            function: true,
            ..Scope::default()
        });
        for param in params {
            self.define(&param.name, param.ty.clone(), *line)?;
        }
        let outside = self.inside.replace((name.clone(), result.clone()));
        self.statements(body)?;
        self.inside = outside;
        self.scopes.pop();

        if *result != Type::Nil && !body.iter().any(leaves) {
            return fail(
                *line,
                format!("{name} gives back {result}, but it can end without a return"),
            );
        }
        Ok(())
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
            Expr::Call {
                function,
                args,
                line,
            } => self.call(function, args, *line),
        }
    }

    fn call(&mut self, callee: &Expr, args: &[Expr], line: usize) -> Result<Type, Error> {
        let (params, result) = match self.expr(callee)? {
            Type::Function(params, result) => (params, *result),
            other => {
                return fail(
                    line,
                    format!("only functions can be called, but this is {other}"),
                );
            }
        };
        let name = match callee {
            Expr::Var { name, .. } => name,
            _ => "this function",
        };
        if args.len() != params.len() {
            let (wanted, got) = (params.len(), args.len());
            return fail(line, format!("{name} needs {wanted} values, but got {got}"));
        }
        for (i, (arg, wanted)) in args.iter().zip(&params).enumerate() {
            let got = self.expr(arg)?;
            if got != *wanted {
                let place = i + 1;
                return fail(
                    line,
                    format!("{name} needs {wanted} for value {place}, but got {got}"),
                );
            }
        }
        Ok(result)
    }

    /// Makes a new name in the innermost scope.
    fn define(&mut self, name: &str, ty: Type, line: usize) -> Result<(), Error> {
        let scope = self.scopes.last_mut().expect("there is always one scope");
        if scope.names.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        if scope.borrowed.contains(name) {
            return fail(
                line,
                format!("a function here already uses the {name} from outside"),
            );
        }
        scope.names.insert(name.to_string(), ty);
        Ok(())
    }

    /// Finds the type of a name, here or further out.
    fn find(&mut self, name: &str, line: usize) -> Result<Type, Error> {
        let mut left_function = false;
        for scope in self.scopes.iter_mut().rev() {
            if let Some(ty) = scope.names.get(name) {
                return Ok(ty.clone());
            }
            if left_function {
                scope.borrowed.insert(name.to_string());
            }
            left_function = left_function || scope.function;
        }
        fail(line, format!("I don't know the name {name}"))
    }
}

/// Does this statement always leave the function?
fn leaves(statement: &Stmt) -> bool {
    match statement {
        Stmt::Return { .. } => true,
        Stmt::Block(body) => body.iter().any(leaves),
        Stmt::If {
            then,
            otherwise: Some(otherwise),
            ..
        } => leaves(then) && leaves(otherwise),
        // Suya has no break, so only a return gets out of this loop.
        Stmt::While { cond, .. } => matches!(cond, Expr::Literal(Value::Bool(true))),
        _ => false,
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
