#pragma once

#include <format>
#include <stdexcept>
#include <string>

/// A mistake in the user's program. Throw one, and main prints it.
struct Mistake : std::runtime_error {
    Mistake(int line, const std::string& message)
        : std::runtime_error(std::format("line {}: {}", line, message)) {}
};
