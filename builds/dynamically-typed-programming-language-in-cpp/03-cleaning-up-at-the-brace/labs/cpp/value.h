#pragma once

#include <string>
#include <variant>

/// Any value a Suya program can hold. std::monostate is C++'s "nothing", our nil.
using Value = std::variant<std::monostate, bool, double, std::string>;

bool truthy(const Value& value);
std::string to_text(const Value& value);
