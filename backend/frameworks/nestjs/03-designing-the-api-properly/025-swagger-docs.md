---
id: 1883c1c7-dfca-4ee1-96aa-7c504ea65b70
---

# Swagger Docs

**Swagger docs are an interactive page, generated from your NestJS code, that lists every endpoint and lets you try it.**

## What Swagger docs are
<!-- bite: 79c6dc01-2509-444d-a429-96f5f089e391 -->

How does the frontend team know what your API accepts? They open the Swagger page. NestJS builds it from your controllers and DTOs, so it stays in step with the code.

## Swagger Docs
<!-- bite: 61cc9a69-2df4-4d02-99d9-1a64f48fc1a5 -->

```bash
npm install @nestjs/swagger swagger-ui-express
```

### Setup in main.ts

```typescript
import { SwaggerModule, DocumentBuilder } from '@nestjs/swagger';

const config = new DocumentBuilder()
  .setTitle('Nextvibe API')
  .setDescription('The Nextvibe backend API')
  .setVersion('1.0')
  .addBearerAuth(
    { type: 'http', scheme: 'bearer', bearerFormat: 'JWT' },
    'access-token',
  )
  .build();

const document = SwaggerModule.createDocument(app, config);
SwaggerModule.setup('docs', app, document, {
  swaggerOptions: { persistAuthorization: true },
});
// now live at: http://localhost:3000/docs
```

### Decorate your controllers

```typescript
import { ApiTags, ApiBearerAuth, ApiOperation, ApiResponse, ApiParam, ApiQuery } from '@nestjs/swagger';

// public controller
@ApiTags('Auth')
@Controller('auth')
export class AuthController {}

// protected controller
@ApiTags('Events')
@ApiBearerAuth('access-token')  // shows lock icon on every route
@Controller('events')
export class EventsController {}

// document individual endpoints
@ApiOperation({ summary: 'Create a new event' })
@ApiResponse({ status: 201, description: 'Event created' })
@ApiResponse({ status: 401, description: 'Unauthorized' })
@Post()
create() {}

// document query params
@ApiQuery({ name: 'lat', required: false, description: 'Latitude' })
@ApiQuery({ name: 'vibeTag', required: false })
@Get()
discover() {}
```

### Document your DTOs

```typescript
import { ApiProperty, ApiPropertyOptional } from '@nestjs/swagger';

export class CreateEventDto {
  @ApiProperty({ example: 'Detty December Kickoff' })
  @IsString()
  title: string;

  @ApiPropertyOptional({ example: 'The biggest party in Lagos' })
  @IsOptional()
  caption?: string;
}
```

> **Minimum useful setup:** just add `@ApiTags()` and `@ApiBearerAuth()` to every controller. That alone gives your frontend developer a browsable, authenticated API explorer.

## About this lesson
<!-- bite: 6efeb5a5-0c35-489f-8a82-83b89f28daf9 -->

Part 15 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
