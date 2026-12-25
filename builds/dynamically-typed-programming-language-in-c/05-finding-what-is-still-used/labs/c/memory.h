#ifndef MEMORY_H
#define MEMORY_H

#include "value.h"

void *allocate(size_t size);
Object *new_object(ObjectKind kind, size_t size);

void protect(Object *object);
void release(int count);

void free_objects(void);
void report(void);

#endif
