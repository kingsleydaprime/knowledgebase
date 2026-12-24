#ifndef PARSER_H
#define PARSER_H

#include "tree.h"

/// Turns source code into a tree, and returns its first statement.
Node *parse(const char *source);

#endif
