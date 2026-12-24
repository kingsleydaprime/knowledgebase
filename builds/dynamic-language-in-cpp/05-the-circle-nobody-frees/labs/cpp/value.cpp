#include "value.h"

namespace {

struct ToText {
    std::string operator()(std::monostate) const { return "nil"; }
    std::string operator()(bool truth) const { return truth ? "true" : "false"; }
    std::string operator()(double number) const { return write_number(number); }
    std::string operator()(const std::string& text) const { return text; }
    std::string operator()(const std::shared_ptr<Function>& function) const {
        return "<fn " + std::string(function->code->name.chars) + ">";
    }
};

} // namespace

/// Only false and nil count as false.
bool truthy(const Value& value) {
    if (const bool* truth = std::get_if<bool>(&value)) return *truth;
    return !std::holds_alternative<std::monostate>(value);
}

std::string to_text(const Value& value) { return std::visit(ToText{}, value); }
