#include "value.h"

#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "error.h"
#include "memory.h"

/// Makes room for text, with a 0 at the end that C expects.
static Text *empty_text(int length) {
    Text *text = (Text *)new_object(OBJECT_TEXT, sizeof(Text) + length + 1);
    text->length = length;
    return text;
}

Value new_text(const char *chars, int length) {
    Text *text = empty_text(length);
    memcpy(text->chars, chars, length);
    return (Value){VALUE_TEXT, {.text = text}};
}

Value new_function(const Node *code, Scope *home) {
    Function *function = (Function *)new_object(OBJECT_FUNCTION, sizeof(Function));
    function->code = code;
    function->home = home;
    return (Value){VALUE_FUNCTION, {.function = function}};
}

/// Only false and nil count as false.
bool truthy(Value value) {
    return value.kind != VALUE_NIL && !(value.kind == VALUE_BOOL && !value.as.truth);
}

bool equal(Value a, Value b) {
    if (a.kind != b.kind) return false;
    switch (a.kind) {
    case VALUE_NIL:
        return true;
    case VALUE_BOOL:
        return a.as.truth == b.as.truth;
    case VALUE_NUMBER:
        return a.as.number == b.as.number;
    case VALUE_TEXT:
        return a.as.text->length == b.as.text->length &&
               memcmp(a.as.text->chars, b.as.text->chars, a.as.text->length) == 0;
    case VALUE_FUNCTION:
        return a.as.function == b.as.function;
    }
    return false;
}

/// The shortest way to write a number that reads back as the same number.
static int write_number(char *out, size_t size, double number) {
    char digits[32];
    int precision = 15;
    do {
        snprintf(digits, sizeof digits, "%.*g", precision, number);
    } while (strtod(digits, NULL) != number && ++precision <= 17);
    return snprintf(out, size, "%s", digits);
}

/// Writes a value into out, and returns the length it needs.
int write_value(char *out, size_t size, Value value) {
    switch (value.kind) {
    case VALUE_NIL:
        return snprintf(out, size, "nil");
    case VALUE_BOOL:
        return snprintf(out, size, "%s", value.as.truth ? "true" : "false");
    case VALUE_NUMBER:
        return write_number(out, size, value.as.number);
    case VALUE_TEXT:
        return snprintf(out, size, "%s", value.as.text->chars);
    case VALUE_FUNCTION: {
        Slice name = value.as.function->code->as.function.name;
        return snprintf(out, size, "<fn %.*s>", name.length, name.start);
    }
    }
    return 0;
}

/// The same, in new memory that the caller must free.
char *value_chars(Value value) {
    int length = write_value(NULL, 0, value);
    char *chars = allocate(length + 1);
    write_value(chars, length + 1, value);
    return chars;
}

/// Puts two values together as one text: "₦" + 1500
Value join(Value left, Value right, int line) {
    int first = write_value(NULL, 0, left);
    int second = write_value(NULL, 0, right);
    if (first > INT_MAX - 1 - second) fail(line, "this text is too long");
    Text *text = empty_text(first + second);
    write_value(text->chars, first + 1, left);
    write_value(text->chars + first, second + 1, right);
    return (Value){VALUE_TEXT, {.text = text}};
}
