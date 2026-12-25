use std::cell::RefCell;
use std::collections::HashMap;
use std::fmt;
use std::rc::Rc;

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

    /// Makes a new name in this scope. The checker knows it is new.
    pub fn define(&self, name: &str, value: Value) {
        self.0.names.borrow_mut().insert(name.to_string(), value);
    }

    /// Finds a name here, or in a scope further out.
    pub fn get(&self, name: &str) -> Value {
        if let Some(value) = self.0.names.borrow().get(name) {
            return value.clone();
        }
        self.outside(name).get(name)
    }

    /// Changes a name that already exists, here or further out.
    pub fn set(&self, name: &str, value: Value) {
        if let Some(slot) = self.0.names.borrow_mut().get_mut(name) {
            *slot = value;
            return;
        }
        self.outside(name).set(name, value);
    }

    fn outside(&self, name: &str) -> &Env {
        let parent = self.0.parent.as_ref();
        parent.unwrap_or_else(|| unreachable!("the checker let the name {name} through"))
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
