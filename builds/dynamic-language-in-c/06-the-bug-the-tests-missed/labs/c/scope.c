#include "scope.h"

#include "error.h"
#include "memory.h"

Scope *new_scope(Scope *parent) {
    Scope *scope = (Scope *)new_object(OBJECT_SCOPE, sizeof(Scope));
    scope->parent = parent;
    return scope;
}

static Entry *look_here(Scope *scope, Slice name) {
    Entry *entry = scope->names;
    while (entry != NULL && !same_slice(entry->name, name)) entry = entry->next;
    return entry;
}

/// Makes a new name in this scope.
void define(Scope *scope, Slice name, Value value, int line) {
    if (look_here(scope, name) != NULL) {
        fail(line, "%.*s already exists here", name.length, name.start);
    }
    Entry *entry = allocate(sizeof(Entry));
    *entry = (Entry){name, value, scope->names};
    scope->names = entry;
    grow(&scope->object, sizeof(Entry));
}

/// Finds where a name's value is kept, here or further out.
Value *find(Scope *scope, Slice name, int line) {
    for (; scope != NULL; scope = scope->parent) {
        Entry *entry = look_here(scope, name);
        if (entry != NULL) return &entry->value;
    }
    fail(line, "I don't know the name %.*s", name.length, name.start);
}
