#include "memory.h"

#include <stdio.h>
#include <stdlib.h>

#include "scope.h"

#define SMALLEST_LIMIT (1024 * 1024)

#ifdef STRESS
static const bool stress = true; // collect every single time
#else
static const bool stress = false;
#endif

static Object *objects = NULL; // every object there is, newest first
static size_t bytes = 0;       // how much they take together
static size_t limit = SMALLEST_LIMIT; // collect when we pass this

static Object **held = NULL; // what the running code is still holding
static int held_count = 0;
static int held_room = 0;

static long made = 0, freed = 0, collections = 0;
static size_t most_bytes = 0;

/// malloc that never gives back NULL. The memory starts as zeros.
void *allocate(size_t size) {
    void *memory = calloc(1, size);
    if (memory == NULL) {
        fprintf(stderr, "no memory left\n");
        exit(1);
    }
    return memory;
}

// Roots.

/// Keeps an object, and all it can reach, until release.
void protect(Object *object) {
    if (held_count == held_room) {
        held_room = held_room == 0 ? 64 : held_room * 2;
        held = realloc(held, held_room * sizeof(Object *));
        if (held == NULL) {
            fprintf(stderr, "no memory left\n");
            exit(1);
        }
    }
    held[held_count++] = object;
}

/// The object behind a value, or NULL if it has none.
static Object *object_of(Value value) {
    if (value.kind == VALUE_TEXT) return &value.as.text->object;
    if (value.kind == VALUE_FUNCTION) return &value.as.function->object;
    return NULL;
}

void protect_value(Value value) { protect(object_of(value)); }

void release(int count) { held_count -= count; }

// Mark.

static Object *todo = NULL; // marked, but not looked into yet

static void mark(Object *object) {
    if (object == NULL || object->marked) return;
    object->marked = true;
    object->todo = todo;
    todo = object;
}

/// Marks everything this object points to.
static void look_into(Object *object) {
    switch (object->kind) {
    case OBJECT_TEXT:
        break;
    case OBJECT_FUNCTION:
        mark(&((Function *)object)->home->object);
        break;
    case OBJECT_SCOPE: {
        Scope *scope = (Scope *)object;
        if (scope->parent != NULL) mark(&scope->parent->object);
        for (Entry *entry = scope->names; entry != NULL; entry = entry->next) {
            mark(object_of(entry->value));
        }
        break;
    }
    }
}

// Sweep.

static void free_object(Object *object) {
    if (object->kind == OBJECT_SCOPE) {
        Entry *entry = ((Scope *)object)->names;
        while (entry != NULL) {
            Entry *next = entry->next;
            free(entry);
            entry = next;
        }
    }
    bytes -= object->size;
    freed++;
    free(object);
}

/// Frees every object without a mark, and wipes the marks off the rest.
static void sweep(void) {
    Object **link = &objects;
    while (*link != NULL) {
        Object *object = *link;
        if (object->marked) {
            object->marked = false;
            link = &object->next;
        } else {
            *link = object->next; // the list now goes round it
            free_object(object);
        }
    }
}

static void collect(void) {
    for (int i = 0; i < held_count; i++) mark(held[i]);
    while (todo != NULL) {
        Object *object = todo;
        todo = object->todo;
        look_into(object);
    }
    sweep();
    collections++;
}

/// Records that an object takes more bytes than before.
void grow(Object *object, size_t size) {
    object->size += size;
    bytes += size;
    if (bytes > most_bytes) most_bytes = bytes;
}

/// Makes an object, and collects first if there is too much already.
Object *new_object(ObjectKind kind, size_t size) {
    if (stress || bytes + size > limit) {
        collect();
        limit = (bytes + size) * 2;
        if (limit < SMALLEST_LIMIT) limit = SMALLEST_LIMIT;
    }
    Object *object = allocate(size);
    object->kind = kind;
    object->next = objects;
    objects = object;
    made++;
    grow(object, size);
    return object;
}

/// Frees everything at the end of the program.
void free_objects(void) {
    held_count = 0;
    sweep();
    free(held);
}

void report(void) {
    fprintf(stderr, "%ld objects made, %ld freed, %ld collections, at most %zu KB at once\n",
            made, freed, collections, most_bytes / 1024);
}
