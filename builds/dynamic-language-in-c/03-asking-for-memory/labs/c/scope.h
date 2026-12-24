#ifndef SCOPE_H
#define SCOPE_H

#include "lexer.h"
#include "value.h"

/// A name and its value. Each scope keeps a list of them.
typedef struct Entry {
    Slice name;
    Value value;
    struct Entry *next;
} Entry;

/// The names made in one place, and an arrow to the scope outside.
typedef struct Scope {
    Entry *names;
    struct Scope *parent;
} Scope;

Scope *new_scope(Scope *parent);
void define(Scope *scope, Slice name, Value value, int line);
Value *find(Scope *scope, Slice name, int line);

#endif
