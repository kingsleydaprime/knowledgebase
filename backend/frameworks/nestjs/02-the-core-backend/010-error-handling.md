---
id: ff5eb8af-0105-4e50-9a02-75c5c21247f0
---

# Error Handling

**Error handling in NestJS is turning every error, database errors included, into a clear HTTP response.**

## What error handling covers
<!-- bite: d599bf66-c05d-443c-84fb-3f668ea84936 -->

What should a client see when the database rejects a write? A clean HTTP error, not a stack trace. Prisma's errors carry codes, and the filter turns each code into the right status.

## Error Handling
<!-- bite: fbf31a68-10b7-4d1e-a8b8-cfd8f60222f6 -->

### Handling Prisma errors in the filter

```typescript
import { Prisma } from '../generated/prisma/client';

if (exception instanceof Prisma.PrismaClientKnownRequestError) {
  if (exception.code === 'P2002') {
    // unique constraint violation
    status = 409;
    message = 'A record with this value already exists';
  }
  if (exception.code === 'P2025') {
    // record not found
    status = 404;
    message = 'Record not found';
  }
}
```

### Common Prisma error codes

| Code | Meaning |
|------|---------|
| `P2002` | Unique constraint violation (duplicate email, username, etc.) |
| `P2025` | Record not found (update/delete on non-existent record) |
| `P2003` | Foreign key constraint failed |
| `P2014` | Relation violation |

## About this lesson
<!-- bite: a4138988-3a09-4ecc-9f07-3f07bf98254d -->

Part 13 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
