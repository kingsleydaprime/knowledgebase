use std::fmt;

/// What kind of value something is. We know it before the program runs.
#[derive(Debug, Clone, PartialEq)]
pub enum Type {
    Nil,
    Bool,
    Number,
    Text,
    /// What a function takes, and what it gives back.
    Function(Vec<Type>, Box<Type>),
}

/// Writes a type the way a Suya program does: fn(number, number): number
impl fmt::Display for Type {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            Type::Nil => write!(f, "nil"),
            Type::Bool => write!(f, "bool"),
            Type::Number => write!(f, "number"),
            Type::Text => write!(f, "text"),
            Type::Function(params, result) => {
                let params: Vec<String> = params.iter().map(Type::to_string).collect();
                write!(f, "fn({})", params.join(", "))?;
                match **result {
                    Type::Nil => Ok(()),
                    _ => write!(f, ": {result}"),
                }
            }
        }
    }
}
