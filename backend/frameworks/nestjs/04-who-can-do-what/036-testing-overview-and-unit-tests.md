---
id: 2b65b86e-58b9-4426-8306-612221517e5e
---

# Testing Overview and Unit Tests

**Testing a NestJS app means checking it at three levels: unit tests for one piece, integration tests with a real database, and end-to-end tests through HTTP.**

## What testing a NestJS app involves
<!-- bite: ae9ed1ec-a8c4-485c-8f0c-7ab419bbc094 -->

How do you know a change didn't break anything?

NestJS comes with Jest pre-configured. Three levels of testing — you need all three.

### The three levels

| Level | What it tests | Speed | Where it lives |
|-------|--------------|-------|---------------|
| **Unit** | One class in isolation. All dependencies are mocked. | Milliseconds | `*.service.spec.ts` next to the file |
| **Integration** | Multiple layers together with a real database. No mocks for tested things. | Seconds | `*.integration.spec.ts` |
| **E2E** | The full HTTP request/response cycle. | Seconds | `test/*.e2e-spec.ts` |

### Running tests

```bash
# run all unit tests
npm run test

# run in watch mode
npm run test:watch

# run with coverage report
npm run test:cov

# run e2e tests
npm run test:e2e

# run a specific file
npm run test -- auth.service.spec.ts

# run tests matching a name pattern
npm run test -- --testNamePattern="should register"
```

> **Tip:** Write tests for the things that could break in production. Auth logic, business rules, edge cases. Don't test NestJS itself or Prisma — test your logic.

## Unit Tests
<!-- bite: e17fe064-5a11-4f64-84ac-63eaeeeee81f -->

A unit test tests one class in complete isolation. Every dependency is replaced with a mock.

```typescript
// src/modules/auth/auth.service.spec.ts
import { Test, TestingModule } from '@nestjs/testing';
import { AuthService } from './auth.service';
import { PrismaService } from '../../shared/prisma/prisma.service';
import { JwtService } from '@nestjs/jwt';
import { ConfigService } from '@nestjs/config';
import { RedisService } from '../../shared/redis/redis.service';
import { ConflictException, UnauthorizedException } from '@nestjs/common';

describe('AuthService', () => {
  let service: AuthService;

  // mock objects — replace real dependencies with fakes you control
  const mockPrisma = {
    user: {
      findFirst:  jest.fn(),
      findUnique: jest.fn(),
      create:     jest.fn(),
      update:     jest.fn(),
    },
    userPreference: { create: jest.fn() },
    $transaction: jest.fn((cb) => cb(mockPrisma)), // execute callback immediately
  };

  const mockJwt = {
    sign: jest.fn().mockReturnValue('mock-token'),
    verify: jest.fn(),
  };

  const mockConfig = {
    get: jest.fn((key: string) => {
      const values: Record<string, string> = {
        JWT_ACCESS_SECRET:      'test-access-secret',
        JWT_REFRESH_SECRET:     'test-refresh-secret',
        JWT_ACCESS_EXPIRES_IN:  '15m',
        JWT_REFRESH_EXPIRES_IN: '30d',
        GOOGLE_CLIENT_ID:       'test-client-id',
        WEB_APP_URL:            'http://localhost:3001',
      };
      return values[key];
    }),
  };

  const mockRedis = {
    set:    jest.fn(),
    get:    jest.fn(),
    del:    jest.fn(),
    exists: jest.fn(),
  };

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [
        AuthService,
        { provide: PrismaService, useValue: mockPrisma },
        { provide: JwtService,    useValue: mockJwt },
        { provide: ConfigService, useValue: mockConfig },
        { provide: RedisService,  useValue: mockRedis },
      ],
    }).compile();

    service = module.get<AuthService>(AuthService);
  });

  afterEach(() => {
    jest.clearAllMocks(); // reset all mock call counts between tests
  });

  describe('register', () => {
    it('should register a new user and return tokens', async () => {
      // arrange
      mockPrisma.user.findFirst.mockResolvedValue(null);
      mockPrisma.user.create.mockResolvedValue({
        id: 'user-uuid',
        email: 'test@nextvibe.com',
        username: 'testuser',
        displayName: 'Test User',
      });
      mockRedis.set.mockResolvedValue('OK');

      // act
      const result = await service.register({
        email: 'test@nextvibe.com',
        username: 'testuser',
        displayName: 'Test User',
        password: 'password123',
      });

      // assert
      expect(result).toHaveProperty('accessToken');
      expect(result).toHaveProperty('refreshToken');
      expect(result.user.email).toBe('test@nextvibe.com');
      expect(mockPrisma.user.create).toHaveBeenCalledTimes(1);
    });

    it('should throw ConflictException when email already exists', async () => {
      mockPrisma.user.findFirst.mockResolvedValue({ id: 'existing-user' });

      await expect(
        service.register({
          email: 'test@nextvibe.com',
          username: 'testuser',
          displayName: 'Test User',
          password: 'password123',
        }),
      ).rejects.toThrow(ConflictException);
    });
  });
});
```

### Useful Jest matchers

```typescript
// equality
expect(result).toBe('exact same value')        // strict equality (===)
expect(result).toEqual({ id: '1' })            // deep equality (objects)
expect(result).toMatchObject({ id: '1' })      // partial match — extra fields OK

// truthiness
expect(result).toBeTruthy()
expect(result).toBeFalsy()
expect(result).toBeNull()
expect(result).toBeDefined()

// properties
expect(result).toHaveProperty('accessToken')
expect(arr).toHaveLength(3)
expect(arr).toContain('value')

// errors
expect(fn).toThrow(NotFoundException)
await expect(asyncFn()).rejects.toThrow('message')
await expect(asyncFn()).resolves.toEqual({ id: '1' })

// mock assertions
expect(mockFn).toHaveBeenCalled()
expect(mockFn).toHaveBeenCalledTimes(1)
expect(mockFn).toHaveBeenCalledWith({ id: 'uuid' })
expect(mockFn).not.toHaveBeenCalled()
```

### Mocking patterns

```typescript
// mock return value once
mockFn.mockResolvedValueOnce({ id: '1' });

// mock return value always
mockFn.mockResolvedValue({ id: '1' });

// mock implementation
mockFn.mockImplementation((id) => ({ id, name: 'test' }));

// mock to throw
mockFn.mockRejectedValue(new Error('DB connection failed'));

// spy on a real method
const spy = jest.spyOn(service, 'generateTokens');
expect(spy).toHaveBeenCalledWith({ sub: 'uuid' });
```

## About this lesson
<!-- bite: fcd7a619-e6d0-41f1-8827-28c86153517a -->

Part 17 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
