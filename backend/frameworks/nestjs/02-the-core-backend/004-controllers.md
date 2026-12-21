---
id: 6bdec737-c5be-4d29-8911-f433ada3b6a9
---

# Controllers

**A controller is the NestJS class that receives HTTP requests, calls services and returns data.**

## What a controller is
<!-- bite: aca0a6d9-a72b-48e5-bdaa-9e16f55849a1 -->

Who answers `GET /events`?

Controllers handle HTTP requests. They call services and return data. Zero business logic — no database calls, no calculations.

```typescript
// imports you'll always need at the top of a controller
import {
  Controller, Get, Post, Patch, Delete,
  Body, Param, Query, Headers,
  HttpCode, HttpStatus, UseGuards,
} from '@nestjs/common';
import { EventsService } from './events.service';
import { CreateEventDto } from './dto/create-event.dto';
import { Public } from '../../common/decorators/public.decorator';
import { CurrentUser } from '../../common/decorators/current-user.decorator';
import type { JwtPayload } from '../../common/types/jwt-payload.type';

@Controller('events')  // base path: /v1/events
export class EventsController {
  constructor(private eventsService: EventsService) {}

  @Public()              // skip JWT check for this route
  @Get(':id')            // GET /v1/events/:id
  findOne(
    @Param('id') id: string,
    @CurrentUser() user: JwtPayload,
  ) {
    return this.eventsService.findById(id, user?.sub);
  }

  @Post()                // POST /v1/events
  @HttpCode(HttpStatus.CREATED)
  create(
    @CurrentUser() user: JwtPayload,
    @Body() dto: CreateEventDto,
  ) {
    return this.eventsService.create(user.sub, dto);
  }
}
```

### Why parameter decorators go before the parameter name

```typescript
findOne(
  @Param('id')      id: string,     // ← extract 'id' from route params
  @Body()           dto: CreateDto,  // ← extract entire body
  @CurrentUser()    user: JwtPayload, // ← extract user from request.user
  @Query('page')    page: number,    // ← extract 'page' from query string
)
// decorator → variable name → type annotation
```

### Multiple query params

Each query param gets its own `@Query()` decorator:

```typescript
@Get()
discoverEvents(
  @Query('page')     page: number = 1,
  @Query('limit')    limit: number = 20,
  @Query('lat')      lat?: number,
  @Query('lng')      lng?: number,
  @Query('vibeTag')  vibeTag?: string,
  @Query('status')   status?: string,
) {
  // client calls: GET /v1/discover/events?page=1&lat=6.4&lng=3.4&vibeTag=afrobeats
}
```

### Parameter decorators reference

| Decorator | What it extracts | Example |
|-----------|-----------------|---------|
| `@Body()` | Entire request body | `@Body() dto: CreateEventDto` |
| `@Body('field')` | Single field from body | `@Body('email') email: string` |
| `@Param('id')` | Route parameter | `@Param('id') id: string` from `/events/:id` |
| `@Query('page')` | Single query param | `@Query('page') page: number` from `?page=1` |
| `@Query()` | All query params as object | `@Query() query: Record<string, string>` |
| `@Headers('key')` | Specific request header | `@Headers('authorization') auth: string` |
| `@CurrentUser()` | Logged-in user (custom) | `@CurrentUser() user: JwtPayload` |

## About this lesson
<!-- bite: c7810cb5-b3d1-4256-aca9-a05a1979d64d -->

Part 4 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
