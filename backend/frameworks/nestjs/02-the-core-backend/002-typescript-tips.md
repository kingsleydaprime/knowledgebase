---
id: 02d1359c-607d-4e91-953c-a4c3c6402254
---

# TypeScript Tips

**These are the TypeScript types and habits you meet constantly in a NestJS codebase.**

## What these TypeScript tips cover
<!-- bite: 0e09f472-113b-48d2-a11e-c2d80ce86b9f -->

Which TypeScript do you actually need for NestJS? Not all of it. A handful of types turn up in almost every file, and knowing where each one comes from makes the errors readable.

## TypeScript Tips
<!-- bite: 9b9c05a4-c0e7-4d70-8dc9-735a2d8bcd35 -->

### The types you'll see constantly

| Type | Where it comes from | What it is |
|------|--------------------|-----------| 
| `ExecutionContext` | `@nestjs/common` | Wraps the current request context — used in guards/interceptors |
| `CallHandler` | `@nestjs/common` | Represents the next handler in the pipeline — used in interceptors |
| `Observable` | `rxjs` | NestJS uses RxJS streams internally — interceptors work with Observables |
| `ArgumentsHost` | `@nestjs/common` | Used in exception filters to access request/response |
| `Reflector` | `@nestjs/core` | Reads metadata set by decorators — used in JwtGuard to check @Public() |
| `JwtPayload` | Your own type | Shape of the decoded JWT — { sub, email, username } |

### Use import type for type-only imports

```typescript
// When you only use something as a TypeScript type annotation
import type { JwtPayload } from '../../common/types/jwt-payload.type';

// Use regular import when you use the value at runtime
import { JwtPayload } from '../../common/types/jwt-payload.type';
```

### Prisma enum imports (v7+)

```typescript
// Enums are in $Enums, not exported directly
import { $Enums } from '../../generated/prisma/client';

// Or cast your DTO enum to the Prisma enum
gameType: dto.gameType as GameType

// Or use $Enums directly
gameType: dto.gameType as $Enums.GameType
```

### When VS Code shows stale errors

```text
Ctrl + Shift + P → TypeScript: Restart TS Server
# or
Ctrl + Shift + P → Developer: Reload Window
```

## About this lesson
<!-- bite: 51ce8475-9395-41d1-ba22-dde9008f9418 -->

Part 16 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
