---
id: d1a03a1e-79ab-409a-8c03-8cfd85961af0
---

# Integration and End-to-End Tests

**An integration test runs your code against a real database; an end-to-end test sends real HTTP requests to the whole app.**

## What an integration test is
<!-- bite: 6f832768-9b80-4552-8045-e9f311720bad -->

Does your code really work with Postgres?

Integration tests use a real database. They verify your code actually works with real Postgres.

### Setup — test database

```bash
# .env.test
DATABASE_URL=postgresql://postgres:password@localhost:5432/nextvibe_test
JWT_ACCESS_SECRET=test-access-secret-long-enough
JWT_REFRESH_SECRET=test-refresh-secret-long-enough
```

```typescript
// src/modules/users/users.service.integration.spec.ts
import { Test } from '@nestjs/testing';
import { UsersService } from './users.service';
import { PrismaService } from '../../shared/prisma/prisma.service';

describe('UsersService (integration)', () => {
  let service: UsersService;
  let prisma: PrismaService;

  beforeAll(async () => {
    const module = await Test.createTestingModule({
      providers: [UsersService, PrismaService],
    }).compile();

    service = module.get(UsersService);
    prisma  = module.get(PrismaService);
    await prisma.onModuleInit();
  });

  afterAll(async () => {
    await prisma.onModuleDestroy();
  });

  beforeEach(async () => {
    // clean up test data before each test — order matters (FK constraints)
    await prisma.follow.deleteMany();
    await prisma.userPreference.deleteMany();
    await prisma.user.deleteMany();
  });

  it('should follow and unfollow a user', async () => {
    const [userA, userB] = await Promise.all([
      prisma.user.create({ data: { email: 'a@test.com', username: 'usera', displayName: 'User A' } }),
      prisma.user.create({ data: { email: 'b@test.com', username: 'userb', displayName: 'User B' } }),
    ]);

    const followResult = await service.follow(userA.id, userB.id);
    expect(followResult.following).toBe(true);
    expect(followResult.isMutual).toBe(false);
  });
});
```

> **Warning:** Always clean up in `beforeEach` — not `afterEach`. If a test fails before cleanup, the next test starts with dirty data.

## End-to-End Tests
<!-- bite: 8989a017-7ab8-45da-9c6b-fdac7e2e357f -->

E2E tests boot the entire NestJS application and send real HTTP requests — exactly like your frontend would.

```typescript
// test/app.e2e-spec.ts
import { Test, TestingModule } from '@nestjs/testing';
import { INestApplication, ValidationPipe } from '@nestjs/common';
import * as request from 'supertest';
import { AppModule } from '../src/app.module';

describe('Auth (e2e)', () => {
  let app: INestApplication;
  let accessToken: string;

  beforeAll(async () => {
    const moduleFixture: TestingModule = await Test.createTestingModule({
      imports: [AppModule],
    }).compile();

    app = moduleFixture.createNestApplication();

    // apply the same global config as main.ts
    app.setGlobalPrefix('v1');
    app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
    app.useGlobalInterceptors(new ResponseInterceptor());
    app.useGlobalFilters(new HttpExceptionFilter());

    await app.init();
  });

  afterAll(async () => { await app.close(); });

  it('POST /v1/auth/register — should register a user', () => {
    return request(app.getHttpServer())
      .post('/v1/auth/register')
      .send({ email: 'e2e@nextvibe.com', username: 'e2euser', displayName: 'E2E User', password: 'password123' })
      .expect(201)
      .expect((res) => {
        expect(res.body.success).toBe(true);
        expect(res.body.data).toHaveProperty('accessToken');
        accessToken = res.body.data.accessToken;
      });
  });

  it('GET /v1/users/me — should return 401 without token', () => {
    return request(app.getHttpServer())
      .get('/v1/users/me')
      .expect(401);
  });

  it('GET /v1/users/me — should return profile with valid token', () => {
    return request(app.getHttpServer())
      .get('/v1/users/me')
      .set('Authorization', `Bearer ${accessToken}`)
      .expect(200);
  });
});
```

### Coverage targets

| Layer | Target | Notes |
|-------|--------|-------|
| Services | 80%+ | Where your business logic lives |
| Controllers | Covered by E2E | Don't unit test controllers directly |
| Utils | 100% | Pure functions, easy to test exhaustively |
| Guards/Interceptors/Filters | Core paths | Happy path + main error case |

## About this lesson
<!-- bite: 942df1db-9955-4d1c-b685-67b18e5186ed -->

Part 18 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
