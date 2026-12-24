#pragma once

#include <cstddef>
#include <memory>
#include <string_view>
#include <unordered_map>

#include "value.h"

/// The names made in one place, and an arrow to the scope outside.
class Scope : public std::enable_shared_from_this<Scope> {
public:
    explicit Scope(std::shared_ptr<Scope> parent);
    ~Scope();
    Scope(const Scope&) = delete; // a scope is a place, so there is only ever one of it
    Scope& operator=(const Scope&) = delete;

    void define(std::string_view name, Value value, int line);
    Value& find(std::string_view name, int line);

    static void empty_all();
    static std::size_t made();
    static std::size_t stuck();

private:
    std::unordered_map<std::string_view, Value> names;
    std::shared_ptr<Scope> parent;
};
