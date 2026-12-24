#pragma once

#include <string_view>
#include <vector>

#include "tree.h"

/// Turns source code into a tree. The tree points into the source, so keep both.
std::vector<Stmt> parse(std::string_view source);
