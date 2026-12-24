#pragma once

#include <memory>
#include <string>
#include <variant>

#include "tree.h"

class Scope;

/// A function's code, and the scope it was made in.
struct Function {
    const Fn* code;              // only looking: the tree owns it
    std::shared_ptr<Scope> home; // one of the owners
};

/// Any value a Suya program can hold. std::monostate is C++'s "nothing", our nil.
using Value =
    std::variant<std::monostate, bool, double, std::string, std::shared_ptr<Function>>;

bool truthy(const Value& value);
std::string to_text(const Value& value);
