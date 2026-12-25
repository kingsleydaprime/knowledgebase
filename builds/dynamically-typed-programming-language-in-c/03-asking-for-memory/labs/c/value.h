#ifndef VALUE_H
#define VALUE_H

#include <stdbool.h>
#include <stddef.h>

/// Text made while the program runs.
typedef struct {
    int length;
    char chars[]; // the letters follow, in the same piece of memory
} Text;

typedef enum { VALUE_NIL, VALUE_BOOL, VALUE_NUMBER, VALUE_TEXT } ValueKind;

/// Any value a Suya program can hold. kind says which part of the union is in use.
typedef struct {
    ValueKind kind;
    union {
        bool truth;
        double number;
        Text *text;
    } as;
} Value;

Value new_text(const char *chars, int length);
Value join(Value left, Value right, int line);

bool truthy(Value value);
bool equal(Value a, Value b);
int write_value(char *out, size_t size, Value value);
char *value_chars(Value value);

#endif
