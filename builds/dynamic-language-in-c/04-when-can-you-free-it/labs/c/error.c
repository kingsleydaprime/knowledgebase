#include "error.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>

_Noreturn void fail(int line, const char *format, ...) {
    fflush(stdout); // what the program printed so far comes first
    fprintf(stderr, "line %d: ", line);
    va_list values;
    va_start(values, format);
    vfprintf(stderr, format, values);
    va_end(values);
    fputc('\n', stderr);
    exit(1);
}
