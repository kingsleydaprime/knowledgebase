use std::fmt;
use std::rc::Rc;

use crate::ast::Function;
use crate::env::Env;

/// Every kind of value a Suya program can hold.
#[derive(Debug, Clone)]
pub enum Value {
    Nil,
    Bool(bool),
    Number(f64),
    Text(Rc<str>),
    /// A function's code, and the scope it was made in.
    Function(Rc<Function>, Env),
}

/// These two only take out what the checker has already promised is there.
impl Value {
    pub fn bool(&self) -> bool {
        match self {
            Value::Bool(b) => *b,
            other => unreachable!("the checker let {other} through as a bool"),
        }
    }

    pub fn number(&self) -> f64 {
        match self {
            Value::Number(n) => *n,
            other => unreachable!("the checker let {other} through as a number"),
        }
    }
}

impl PartialEq for Value {
    fn eq(&self, other: &Value) -> bool {
        match (self, other) {
            (Value::Nil, Value::Nil) => true,
            (Value::Bool(a), Value::Bool(b)) => a == b,
            (Value::Number(a), Value::Number(b)) => a == b,
            (Value::Text(a), Value::Text(b)) => a == b,
            (Value::Function(a, home_a), Value::Function(b, home_b)) => {
                Rc::ptr_eq(a, b) && home_a.same(home_b)
            }
            _ => false,
        }
    }
}

impl fmt::Display for Value {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Value::Nil => write!(f, "nil"),
            Value::Bool(b) => write!(f, "{b}"),
            Value::Number(n) => write!(f, "{n}"),
            Value::Text(text) => write!(f, "{text}"),
            Value::Function(function, _) => write!(f, "<fn {}>", function.name),
        }
    }
}
