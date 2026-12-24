#pragma once

#include <string_view>
#include <unordered_map>

#include "value.h"

/// The names made in one place, and an arrow to the scope outside.
class Scope {
public:
    explicit Scope(Scope* parent) : parent(parent) {}
    Scope(const Scope&) = delete; // a scope is a place, so there is only ever one of it
    Scope& operator=(const Scope&) = delete;

    void define(std::string_view name, Value value, int line);
    Value& find(std::string_view name, int line);

private:
    std::unordered_map<std::string_view, Value> names;
    Scope* parent; // only looking: it lives longer than we do
};
