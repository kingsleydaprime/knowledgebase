#include "memory.h"

#include <stdio.h>
#include <stdlib.h>

/// malloc that never gives back NULL. The memory starts as zeros.
void *allocate(size_t size) {
    void *memory = calloc(1, size);
    if (memory == NULL) {
        fprintf(stderr, "no memory left\n");
        exit(1);
    }
    return memory;
}
