---
id: c768f065-f102-4f4c-b0b9-a11da003c9bb
---

# Services

**A service is the NestJS class that holds the business logic: it talks to the database, calls other services and throws exceptions.**

## What a service is
<!-- bite: 6cdebca5-6efb-421e-ba56-e191ea04ccf2 -->

Where does the real work happen?

Services contain all business logic. They talk to the database, call other services, throw exceptions, and return data.

### Dependency injection — done in the constructor

NestJS reads the TypeScript types on constructor parameters and automatically creates and provides those instances. You never call `new SomeService()` yourself.

```typescript
// imports you'll always need at the top of a service
import { Injectable, NotFoundException, ForbiddenException,
         BadRequestException, ConflictException, UnauthorizedException
} from '@nestjs/common';
import { PrismaService } from '../../shared/prisma/prisma.service';
import { RedisService } from '../../shared/redis/redis.service';
import { ConfigService } from '@nestjs/config';

@Injectable()
export class EventsService {
  constructor(
    private prisma: PrismaService,     // ← NestJS injects PrismaService
    private redis: RedisService,       // ← NestJS injects RedisService
    private config: ConfigService,     // ← NestJS injects ConfigService
  ) {}
  // you never write: new PrismaService() — NestJS handles it
}
```

> **Note:** For injection to work: the class being injected is marked `@Injectable()`, it's listed in `providers` of its module, and that module either exports it or is `@Global()`.

### NestJS built-in HTTP exceptions

| Exception | HTTP Status | When to use |
|-----------|------------|-------------|
| `NotFoundException` | 404 | Resource doesn't exist |
| `UnauthorizedException` | 401 | Not logged in / bad token |
| `ForbiddenException` | 403 | Logged in but not allowed |
| `BadRequestException` | 400 | Invalid input not caught by DTO |
| `ConflictException` | 409 | Resource already exists (duplicate) |
| `InternalServerErrorException` | 500 | Unexpected server error |

## About this lesson
<!-- bite: 785c19fc-72c5-402f-b917-4218137aa6dd -->

Part 5 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
