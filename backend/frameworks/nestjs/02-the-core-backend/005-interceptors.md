---
id: f696add4-f0d8-4a14-a5b3-a043c7ba83e3
---

# Interceptors

**An interceptor is NestJS code that wraps the request and response, running before and after the controller.**

## What an interceptor is
<!-- bite: 4696f4b7-375b-4f65-a8c0-0ad1061282d4 -->

How do you change every response the same way?

Interceptors wrap around the request/response cycle. They run before and after the controller. Almost always global.

```typescript
// imports for interceptors
import {
  Injectable, NestInterceptor, ExecutionContext, CallHandler
} from '@nestjs/common';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';

// ResponseInterceptor — wraps ALL responses in { success: true, data: ... }
@Injectable()
export class ResponseInterceptor implements NestInterceptor {
  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    // next.handle() = the controller method running
    // .pipe(map(...)) = transform what comes back from it
    return next.handle().pipe(
      map((data) => ({ success: true, data })),
    );
  }
}

// main.ts
app.useGlobalInterceptors(new ResponseInterceptor());
```

> **Tip:** Because the interceptor wraps everything in `{ success: true, data }`, your controllers just return the raw data — no need to manually wrap responses anywhere.

## About this lesson
<!-- bite: 3be4de66-029a-489e-a2bd-350f62d68ad1 -->

Part 8 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
