---
id: 76d92536-91ed-4595-963e-3d81b2cbd8e3
---

# Decorators

**A decorator is a function written with `@` that attaches behaviour or information to a class, method or parameter.**

## What a decorator is
<!-- bite: 810628f6-8ce7-4dbd-b91f-35f2d3189d62 -->

Where does `@CurrentUser()` come from? You write it. NestJS is built from decorators like `@Controller()` and `@Get()`, and your own let you pull common things, like the logged-in user, out of the request in one word.

## Decorators
<!-- bite: 4cb1ad0b-da17-488e-8a23-de654040d961 -->

### Custom parameter decorator

```typescript
// @CurrentUser() — extracts request.user (set by Passport)
export const CurrentUser = createParamDecorator(
  (_data: unknown, ctx: ExecutionContext) => {
    const request = ctx.switchToHttp().getRequest();
    return request.user;
  },
);

// usage in controller
getMe(@CurrentUser() user: JwtPayload) {}
```

### Custom metadata decorator

```typescript
// @Public() — tells JwtGuard to skip authentication
export const IS_PUBLIC_KEY = 'isPublic';
export const Public = () => SetMetadata(IS_PUBLIC_KEY, true);
```

### All decorators you'll use regularly

| Decorator | Where | What it does |
|-----------|-------|-------------|
| `@Injectable()` | Service, Guard, Pipe, Interceptor | Marks class as manageable by NestJS DI |
| `@Module()` | Module class | Defines a NestJS module |
| `@Controller()` | Controller class | Defines base route path |
| `@Global()` | Module class | Makes module available everywhere |
| `@Get/Post/Patch/Delete()` | Controller method | Maps HTTP method + path |
| `@HttpCode()` | Controller method | Overrides default status code |
| `@UseGuards()` | Class or method | Apply guard to specific scope |
| `@Public()` | Class or method | Custom — skip JWT auth |
| `@CurrentUser()` | Method parameter | Custom — inject logged-in user |

## About this lesson
<!-- bite: 3ee8fc2f-877a-4684-9fbf-f0f454f4443c -->

Part 10 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
