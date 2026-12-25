#ifndef ERROR_H
#define ERROR_H

/// Reports a mistake in the user's program, and stops.
_Noreturn void fail(int line, const char *format, ...);

#endif
