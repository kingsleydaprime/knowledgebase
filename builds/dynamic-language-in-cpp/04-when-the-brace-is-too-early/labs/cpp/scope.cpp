#include "scope.h"

#include <utility>

#include "error.h"

Scope::Scope(std::shared_ptr<Scope> parent) : parent(std::move(parent)) {}

/// Makes a new name in this scope.
void Scope::define(std::string_view name, Value value, int line) {
    bool added = names.try_emplace(name, std::move(value)).second;
    if (!added) throw Mistake(line, std::format("{} already exists here", name));
}

/// Finds where a name's value is kept, here or further out.
Value& Scope::find(std::string_view name, int line) {
    for (Scope* scope = this; scope != nullptr; scope = scope->parent.get()) {
        auto found = scope->names.find(name);
        if (found != scope->names.end()) return found->second;
    }
    throw Mistake(line, std::format("I don't know the name {}", name));
}
