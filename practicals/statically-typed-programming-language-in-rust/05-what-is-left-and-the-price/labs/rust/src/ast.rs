use std::fmt;
use std::rc::Rc;

use crate::types::Type;
use crate::value::Value;

/// An expression: a piece of the program that has a value.
#[derive(Debug)]
pub enum Expr {
    Literal(Value),
    Var {
        name: String,
        line: usize,
    },
    Assign {
        name: String,
        value: Box<Expr>,
        line: usize,
    },
    Unary {
        op: &'static str,
        right: Box<Expr>,
        line: usize,
    },
    Binary {
        left: Box<Expr>,
        op: &'static str,
        right: Box<Expr>,
        line: usize,
    },
    Call {
        function: Box<Expr>,
        args: Vec<Expr>,
        line: usize,
    },
}

/// A statement: a piece of the program that does something.
#[derive(Debug)]
pub enum Stmt {
    Let {
        name: String,
        /// The type after the name, if the program gives one.
        ty: Option<Type>,
        value: Expr,
        line: usize,
    },
    Print(Expr),
    Expr(Expr),
    Block(Vec<Stmt>),
    If {
        cond: Expr,
        then: Box<Stmt>,
        otherwise: Option<Box<Stmt>>,
        line: usize,
    },
    While {
        cond: Expr,
        body: Box<Stmt>,
        line: usize,
    },
    Fn(Rc<Function>),
    Return {
        value: Expr,
        line: usize,
    },
}

/// One name in the brackets of a function, with its type: price: number
#[derive(Debug)]
pub struct Param {
    pub name: String,
    pub ty: Type,
}

/// The code of a function: fn add(a: number, b: number): number { return a + b; }
#[derive(Debug)]
pub struct Function {
    pub name: String,
    pub params: Vec<Param>,
    /// What it gives back. Nil if the program names no type.
    pub result: Type,
    pub body: Vec<Stmt>,
    pub line: usize,
}

/// Writes an expression with brackets around each piece: (+ 1 (* 2 3))
impl fmt::Display for Expr {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Expr::Literal(Value::Text(text)) => write!(f, "\"{text}\""),
            Expr::Literal(value) => write!(f, "{value}"),
            Expr::Var { name, .. } => write!(f, "{name}"),
            Expr::Assign { name, value, .. } => write!(f, "(= {name} {value})"),
            Expr::Unary { op, right, .. } => write!(f, "({op} {right})"),
            Expr::Binary {
                left, op, right, ..
            } => write!(f, "({op} {left} {right})"),
            Expr::Call { function, args, .. } => {
                write!(f, "(call {function}")?;
                for arg in args {
                    write!(f, " {arg}")?;
                }
                write!(f, ")")
            }
        }
    }
}
