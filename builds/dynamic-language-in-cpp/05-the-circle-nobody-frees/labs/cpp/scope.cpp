#include "scope.h"

#include <unordered_set>
#include <utility>
#include <vector>

#include "error.h"

namespace {

std::unordered_set<Scope*> living; // every scope that hasn't been freed
std::size_t total = 0;            // how many were ever made
std::size_t stuck_count = 0;      // how many were left when the program ended

} // namespace

Scope::Scope(std::shared_ptr<Scope> parent) : parent(std::move(parent)) {
    living.insert(this);
    total++;
}

Scope::~Scope() { living.erase(this); }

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

/// Empties every scope that is left, which breaks every circle.
void Scope::empty_all() {
    stuck_count = living.size();
    std::vector<std::shared_ptr<Scope>> left; // holds them all until we finish
    for (Scope* scope : living) left.push_back(scope->shared_from_this());
    for (const auto& scope : left) scope->names.clear();
}

std::size_t Scope::made() { return total; }
std::size_t Scope::stuck() { return stuck_count; }
