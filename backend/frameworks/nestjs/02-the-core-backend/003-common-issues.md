---
id: 8279981a-db49-4f15-9767-b7abd385455e
---

# Common Issues

**These are the NestJS errors you'll hit most often, each with its cause and its fix.**

## What these issues are
<!-- bite: c843588f-da7c-4d39-9225-8cd03a5e403b -->

Why does Nest say it "can't resolve dependencies"? Most NestJS errors come from a short list of mistakes, and each prints a message you can learn to recognise. Each issue here starts with the exact error text and ends with the fix.

## Common Issues
<!-- bite: 37c6c9c4-a574-4d24-ae5f-941168185cea -->

### UnknownDependenciesException

```text
Error: Nest can't resolve dependencies of AuthService (?, JwtService)
```

Fix checklist:
1. Is the class marked `@Injectable()`?
2. Is it in the `providers` array of its module?
3. If from another module — is that module imported AND does it export the service?
4. Is it a plain class (like `OAuth2Client`)? Don't inject it — instantiate with `new` inside the constructor body.

### Circular dependency

```typescript
// Fix — use forwardRef()
@Module({
  imports: [forwardRef(() => UsersModule)],
})

// In the service constructor:
constructor(
  @Inject(forwardRef(() => UsersService))
  private usersService: UsersService,
) {}
```

### Prisma: id is undefined in where clause

```text
Error: Argument where needs at least one argument. id: undefined
```

Check: what does `JwtStrategy.validate()` return? Is the token payload using `sub` or `id`? Be consistent everywhere.

### ValidationPipe not working

```typescript
// Cause: using interface instead of class for DTO
export class CreateEventDto {}    // ✅ decorators work
export interface CreateEventDto {} // ❌ decorators don't work on interfaces
```

### OOM on Render / Railway free tier

```json
// package.json
"start": "node --max-old-space-size=400 dist/src/main.js"
```

Also set environment variable: `NODE_OPTIONS=--max-old-space-size=400`

### Prisma ESM/CJS conflict

```prisma
generator client {
  provider     = "prisma-client-js"
  moduleFormat = "cjs"  // ← this fixes it
}
```

### Route param conflicts — static vs dynamic

```typescript
// static routes MUST come before dynamic ones
@Get('me/created')   // ← define first
getMyEvents() {}

@Get(':id')          // ← define after
findOne() {}
```

### TLS error with managed databases (Aiven, etc.)

```typescript
// In PrismaService constructor — pass Pool directly
const pool = new Pool({
  connectionString: process.env.DATABASE_URL!,
  ssl: { rejectUnauthorized: false },
});
const adapter = new PrismaPg(pool);
super({ adapter });
```

## About this lesson
<!-- bite: a7823484-2933-410a-903a-df818bae5419 -->

Part 20 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
