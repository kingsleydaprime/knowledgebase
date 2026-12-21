---
id: 81a65329-94d3-4990-9f84-6715da458c80
---

# Exception Filters

**An exception filter catches errors thrown anywhere in a NestJS app and formats them into one consistent error response.**

## What an exception filter is
<!-- bite: e73ab366-ec92-42f8-b9cf-36f8318dede4 -->

Why should all your errors look the same?

Filters catch errors thrown anywhere in your app and format them into a consistent error response.

```typescript
// imports for exception filters
import {
  ExceptionFilter, Catch, ArgumentsHost,
  HttpException, HttpStatus,
} from '@nestjs/common';
import { Request, Response } from 'express';

@Catch()  // catches everything — not just HttpException
export class HttpExceptionFilter implements ExceptionFilter {
  private readonly logger = new Logger(HttpExceptionFilter.name);

  catch(exception: unknown, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const response = ctx.getResponse<Response>();

    let status = HttpStatus.INTERNAL_SERVER_ERROR;
    let code = 'INTERNAL_SERVER_ERROR';
    let message = 'Something went wrong';

    if (exception instanceof HttpException) {
      status = exception.getStatus();
      const exceptionResponse = exception.getResponse();

      if (typeof exceptionResponse === 'object') {
        const res = exceptionResponse as any;
        // handles class-validator errors (array of messages)
        message = Array.isArray(res.message)
          ? res.message[0]
          : res.message ?? message;
        code = res.error?.toUpperCase().replace(/ /g, '_') ?? code;
      } else {
        message = exceptionResponse as string;
        code = HttpStatus[status] ?? code;
      }
    }

    if (status === HttpStatus.INTERNAL_SERVER_ERROR) {
      this.logger.error(exception);
    }

    response.status(status).json({
      success: false,
      error: { code, message },
    });
  }
}

// main.ts — always global
app.useGlobalFilters(new HttpExceptionFilter());
```

### Where errors come from

| Source | Example |
|--------|---------|
| Your services | `throw new NotFoundException('Event not found')` |
| ValidationPipe | Automatically throws 400 when DTO validation fails |
| JwtGuard | Automatically throws 401 when token is missing or invalid |
| ThrottlerGuard | Automatically throws 429 when rate limit exceeded |
| Prisma errors | Unique constraint violations, connection errors |

## About this lesson
<!-- bite: 9c5952a7-73c5-4dee-9fce-3dfac212caf8 -->

Part 9 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
