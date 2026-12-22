---
id: 70f59e4a-6b7c-44f7-96f6-e2d30114f059
---

# Security and CORS

**CORS is the browser rule that decides which other websites may call your API; security here means the settings that keep a NestJS API safe.**

## What CORS and API security are
<!-- bite: 4dd0e289-4051-47de-9bc8-e7e036561357 -->

Why does the browser block your own frontend? Because it runs on a different origin, and the API hasn't said that origin is allowed. CORS settings say it; a few more settings protect the rest of the API.

## Security & CORS
<!-- bite: 3b5afa63-8d06-484e-bb5d-7c443f255f61 -->

### CORS

```typescript
// main.ts
app.enableCors({
  origin: [
    'http://localhost:3001',    // local web dev
    'https://yourapp.com',      // production web
  ],
  methods: ['GET', 'POST', 'PATCH', 'DELETE', 'OPTIONS'],
  credentials: true,            // allow cookies/auth headers
});
```

### Helmet — security headers

```bash
npm install helmet
```

```typescript
// main.ts
import helmet from 'helmet';
app.use(helmet());  // sets X-Frame-Options, CSP, HSTS, etc.
```

### Rate limiting

```bash
npm install @nestjs/throttler
```

```typescript
// app.module.ts
ThrottlerModule.forRoot([{ ttl: 60000, limit: 100 }]),

providers: [{ provide: APP_GUARD, useClass: ThrottlerGuard }]

// Tighter limits on auth routes
@Throttle({ default: { ttl: 60000, limit: 5 } })
@Post('login')
login() {}

// Skip rate limiting on specific routes
@SkipThrottle()
@Get('health')
health() {}
```

### Global prefix

```typescript
// main.ts — all routes become /v1/...
app.setGlobalPrefix('v1');
```

## About this lesson
<!-- bite: ef4a760d-581c-4f57-aa03-aabb7c75985a -->

Part 11 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
