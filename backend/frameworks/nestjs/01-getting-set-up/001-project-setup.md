---
id: 053a1cf6-21dc-41aa-8928-1ec541469ed1
---

# Project Setup

**Project setup is the fixed sequence of steps that turns an empty folder into a working NestJS backend.**

## What project setup is
<!-- bite: fe7f0d84-b4a7-450d-b78d-0e5f5366486a -->

Where does every new NestJS project start?

Every new NestJS project follows this exact sequence. Don't skip steps.

### 1. Install CLI and create project

```bash
npm install -g @nestjs/cli
nest new project-name
# pick npm or pnpm — be consistent with your team
cd project-name
```

### 2. Install core dependencies

```bash
# Auth
npm install @nestjs/jwt @nestjs/passport passport passport-jwt
npm install -D @types/passport-jwt

# Config
npm install @nestjs/config

# Validation
npm install class-validator class-transformer

# Database
npm install @prisma/client @prisma/adapter-pg
npm install -D prisma

# Redis + Queues
npm install ioredis @nestjs/bullmq bullmq

# Storage
npm install @aws-sdk/client-s3 @aws-sdk/s3-request-presigner

# Utilities
npm install argon2 uuid
npm install -D @types/uuid
```

### 3. Delete NestJS boilerplate

```bash
rm src/app.controller.ts
rm src/app.service.ts
rm src/app.controller.spec.ts
```

### 4. Set up folder structure

```text
src/
  modules/       # feature modules (auth, users, events...)
  shared/        # injectable infrastructure (prisma, redis, storage)
  common/        # NestJS mechanics (guards, interceptors, filters, decorators)
  utils/         # pure functions (no NestJS dependencies)
  config/        # environment config files
  workers/       # BullMQ job processors
```

### 5. Create .env and .env.example

```bash
# .env — your real secrets, NEVER commit this
NODE_ENV=development
PORT=3000
API_PREFIX=v1
DATABASE_URL=postgresql://postgres:password@localhost:5432/mydb
REDIS_HOST=localhost
REDIS_PORT=6379
JWT_ACCESS_SECRET=generate-with-crypto
JWT_REFRESH_SECRET=generate-with-crypto
JWT_ACCESS_EXPIRES_IN=15m
JWT_REFRESH_EXPIRES_IN=30d
```

> **Generate JWT secrets:** `node -e "console.log(require('crypto').randomBytes(64).toString('hex'))"` — run twice, use different secrets for access and refresh.

### 6. Set up main.ts

```typescript
async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  const reflector = app.get(Reflector);

  app.setGlobalPrefix('v1');               // all routes prefixed /v1
  app.useGlobalGuards(new JwtGuard(reflector)); // protect all routes by default
  app.useGlobalPipes(new ValidationPipe({
    whitelist: true,             // strip unknown fields
    forbidNonWhitelisted: true,  // throw on unknown fields
    transform: true,             // auto-transform types
  }));
  app.useGlobalInterceptors(new ResponseInterceptor());
  app.useGlobalFilters(new HttpExceptionFilter());
  app.enableCors({ origin: ['http://localhost:3001'], credentials: true });

  await app.listen(process.env.PORT ?? 3000);
}
```

## About this lesson
<!-- bite: b37e08a4-c1d3-4f08-bfd3-e8e0dd89ecfb -->

Part 1 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
