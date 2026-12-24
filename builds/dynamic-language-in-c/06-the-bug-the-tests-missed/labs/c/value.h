#ifndef VALUE_H
#define VALUE_H

#include <stdbool.h>
#include <stddef.h>

#include "tree.h"

typedef enum { OBJECT_TEXT, OBJECT_FUNCTION, OBJECT_SCOPE } ObjectKind;

typedef struct Object Object;

/// The start of everything the collector looks after.
struct Object {
    ObjectKind kind;
    bool marked;  // did we reach it this time?
    size_t size;  // how many bytes it takes
    Object *next; // the object made before it
    Object *todo; // the next one waiting to be looked into
};

typedef struct Scope Scope;

/// Text made while the program runs.
typedef struct {
    Object object;
    int length;
    char chars[]; // the letters follow, in the same piece of memory
} Text;

/// A function's code, and the scope it was made in.
typedef struct {
    Object object;
    const Node *code;
    Scope *home;
} Function;

typedef enum { VALUE_NIL, VALUE_BOOL, VALUE_NUMBER, VALUE_TEXT, VALUE_FUNCTION } ValueKind;

/// Any value a Suya program can hold. kind says which part of the union is in use.
typedef struct {
    ValueKind kind;
    union {
        bool truth;
        double number;
        Text *text;
        Function *function;
    } as;
} Value;

Value new_text(const char *chars, int length);
Value new_function(const Node *code, Scope *home);
Value join(Value left, Value right, int line);

bool truthy(Value value);
bool equal(Value a, Value b);
int write_value(char *out, size_t size, Value value);
char *value_chars(Value value);

#endif
