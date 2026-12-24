use std::cell::RefCell;
use std::collections::HashMap;
use std::fmt;
use std::rc::Rc;

use crate::error::{Error, fail};
use crate::value::Value;

/// A scope: the names made inside it, and the scope around it.
/// Cloning an Env copies the arrow, not the names.
#[derive(Clone)]
pub struct Env(Rc<Scope>);

struct Scope {
    names: RefCell<HashMap<String, Value>>,
    parent: Option<Env>,
}

impl Env {
    pub fn new(parent: Option<Env>) -> Env {
        Env(Rc::new(Scope {
            names: RefCell::new(HashMap::new()),
            parent,
        }))
    }

    /// Makes a new name in this scope.
    pub fn define(&self, name: &str, value: Value, line: usize) -> Result<(), Error> {
        let mut names = self.0.names.borrow_mut();
        if names.contains_key(name) {
            return fail(line, format!("{name} already exists here"));
        }
        names.insert(name.to_string(), value);
        Ok(())
    }

    /// Finds a name here, or in a scope further out.
    pub fn get(&self, name: &str, line: usize) -> Result<Value, Error> {
        if let Some(value) = self.0.names.borrow().get(name) {
            return Ok(value.clone());
        }
        match &self.0.parent {
            Some(parent) => parent.get(name, line),
            None => fail(line, format!("I don't know the name {name}")),
        }
    }

    /// Changes a name that already exists, here or further out.
    pub fn set(&self, name: &str, value: Value, line: usize) -> Result<(), Error> {
        if let Some(slot) = self.0.names.borrow_mut().get_mut(name) {
            *slot = value;
            return Ok(());
        }
        match &self.0.parent {
            Some(parent) => parent.set(name, value, line),
            None => fail(line, format!("I don't know the name {name}")),
        }
    }

    pub fn same(&self, other: &Env) -> bool {
        Rc::ptr_eq(&self.0, &other.0)
    }
}

/// A scope can hold a function that points back to the scope,
/// so printing the names could go round for ever. We don't try.
impl fmt::Debug for Env {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "Env")
    }
}
