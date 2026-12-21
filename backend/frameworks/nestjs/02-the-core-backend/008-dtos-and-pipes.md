---
id: 7321dfb4-b7f8-4a6c-98fe-c018ee0d399e
---

# DTOs and Pipes

**A DTO (data transfer object) is a class that defines the shape of a request body and validates it; a pipe is what runs that validation.**

## What a DTO is
<!-- bite: 42acff30-4586-40c6-8e4a-9db7bd4cfc7b -->

How do you reject a bad request body before it reaches your code?

DTOs define the shape of request bodies and validate them automatically using `class-validator` decorators. They are TypeScript **classes**, not interfaces — because decorators only work on classes.

```typescript
// imports you'll always need at the top of a DTO file
import {
  IsString, IsNotEmpty, IsOptional, IsEmail, IsUUID,
  IsEnum, IsArray, IsNumber, IsDateString, IsBoolean,
  MinLength, MaxLength, Min, Max, ValidateNested,
} from 'class-validator';
import { Type } from 'class-transformer'; // needed for nested objects

export class CreateEventDto {
  @IsString()
  @IsNotEmpty()
  title: string;

  @IsDateString()
  startsAt: string;

  @IsNumber()
  @IsOptional()
  capacity?: number;

  @IsArray()
  @ValidateNested({ each: true })
  @Type(() => CreateTicketTierDto)  // needed for nested object validation
  ticketTiers: CreateTicketTierDto[];
}
```

### Common class-validator decorators

| Decorator | What it does |
|-----------|-------------|
| `@IsString()` | Must be a string |
| `@IsNotEmpty()` | Cannot be empty string |
| `@IsOptional()` | Field is not required — skips other validators if missing |
| `@IsEmail()` | Must be valid email format |
| `@IsUUID()` | Must be a valid UUID |
| `@IsEnum(MyEnum)` | Must be one of the enum values |
| `@IsArray()` | Must be an array |
| `@MinLength(8)` | Minimum string length |
| `@MaxLength(100)` | Maximum string length |
| `@IsDateString()` | Must be ISO date string |
| `@IsNumber()` | Must be a number |
| `@Min(0)` | Minimum numeric value |
| `@ValidateNested()` | Validate nested object — always pair with `@Type()` |

> **Tip:** Always use `transform: true` in ValidationPipe. It converts `@Query('page')` from string "1" to number 1 automatically. Without it, pagination breaks.

## Pipes
<!-- bite: c7e63e42-f959-4974-b979-7d63ba40cd63 -->

Pipes run after guards. They validate and transform incoming data before it hits your controller. Set globally in `main.ts`.

```typescript
// main.ts — set once, applies to all routes
app.useGlobalPipes(new ValidationPipe({
  whitelist: true,             // strips unknown fields from body
  forbidNonWhitelisted: true,  // throws 400 if unknown fields sent
  transform: true,             // auto-converts types (string → number)
}));
```

### Built-in pipes for route params

```typescript
// parse and validate a UUID param
@Get(':id')
findOne(@Param('id', ParseUUIDPipe) id: string) {}

// parse page number from query string
@Get()
findAll(@Query('page', ParseIntPipe) page: number) {}
```

## About this lesson
<!-- bite: 6961537d-a1b5-4a3f-95b4-675b5219d080 -->

Part 6 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
