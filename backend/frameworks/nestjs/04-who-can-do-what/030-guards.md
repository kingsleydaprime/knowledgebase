---
id: 522e13f0-07a6-4ba1-ac24-a56b088dd44e
---

# Guards

**A guard is NestJS code that runs before the controller and decides whether a request may go through.**

## What a guard is
<!-- bite: a677898a-7d8c-4707-bbf5-acf186eeea01 -->

Who decides whether a request gets in?

Guards run first in the request pipeline. They decide whether to allow the request through. Return `true` = proceed, `false` = block with 403.

### Where to define guards

| Scope | How | When |
|-------|-----|------|
| Global | `app.useGlobalGuards()` in main.ts | JwtGuard — protects every route by default |
| Global (DI) | `APP_GUARD` provider in AppModule | ThrottlerGuard — needs to inject other services |
| Controller | `@UseGuards(RolesGuard)` on class | All routes in that controller need the guard |
| Route | `@UseGuards(RolesGuard)` on method | Only one specific route needs the guard |

### What is Reflector?

`Reflector` is a NestJS utility that reads metadata attached to routes by decorators. When you put `@Public()` on a route, that decorator stamps invisible data onto the route handler. `Reflector` is how guards read that stamp.

```typescript
// @Public() stamps metadata onto the route:
export const Public = () => SetMetadata('isPublic', true);

// Reflector reads that metadata inside the guard:
const isPublic = this.reflector.getAllAndOverride('isPublic', [
  context.getHandler(),  // check the method first
  context.getClass(),    // then check the controller class
]);
// getAllAndOverride checks both and returns the first truthy value found
```

### What is AuthGuard and why extend it?

`AuthGuard('jwt')` is a pre-built Passport guard that already knows how to extract a JWT from the Authorization header, verify it, call your `JwtStrategy.validate()`, and attach the result to `request.user`. You extend it only to add the `@Public()` skip logic on top.

```typescript
// imports for guards
import { Injectable, ExecutionContext } from '@nestjs/common';
import { Reflector } from '@nestjs/core';
import { AuthGuard } from '@nestjs/passport';
import { IS_PUBLIC_KEY } from '../../../common/decorators/public.decorator';

@Injectable()
export class JwtGuard extends AuthGuard('jwt') {
  constructor(private reflector: Reflector) {
    super(); // ← must call super() when extending
  }

  canActivate(context: ExecutionContext) {
    // step 1: check if this route is marked @Public()
    const isPublic = this.reflector.getAllAndOverride(IS_PUBLIC_KEY, [
      context.getHandler(),
      context.getClass(),
    ]);

    // step 2: if public, skip all JWT checks entirely
    if (isPublic) return true;

    // step 3: run AuthGuard's built-in JWT verification
    // super.canActivate() does: extract token → verify → call JwtStrategy.validate()
    return super.canActivate(context);
  }
}
```

> **Note:** 401 = not authenticated (no valid token). 403 = authenticated but not authorized (valid token, wrong permissions).

## About this lesson
<!-- bite: 203facf7-916c-486c-a233-1c5406475a60 -->

Part 7 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
