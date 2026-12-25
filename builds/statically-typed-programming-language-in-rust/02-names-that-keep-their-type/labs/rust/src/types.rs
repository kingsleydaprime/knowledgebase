use std::fmt;

/// What kind of value something is. We know it before the program runs.
#[derive(Debug, Clone, PartialEq)]
pub enum Type {
    Nil,
    Bool,
    Number,
    Text,
}

/// Writes a type the way a Suya program does.
impl fmt::Display for Type {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Type::Nil => write!(f, "nil"),
            Type::Bool => write!(f, "bool"),
            Type::Number => write!(f, "number"),
            Type::Text => write!(f, "text"),
        }
    }
}
