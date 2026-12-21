---
id: 38a32b97-f749-4220-a6d0-49846b5173dc
---

# Advanced Patterns

**Advanced patterns are the designs a NestJS app reaches for as it grows, starting with event-driven code that reacts to things happening instead of calling everything directly.**

## What these patterns are
<!-- bite: 9d2504ec-d252-49f5-92e7-dedbc1d78d1b -->

What happens when one action has to trigger five others? Calling each one directly ties them all together. An event lets the first part announce what happened, and anything interested reacts.

## Advanced Patterns
<!-- bite: 76ab02df-9868-48b3-9b78-721b3cd13b29 -->

### Event-driven architecture with NestJS EventEmitter

```bash
npm install @nestjs/event-emitter
```

```typescript
// app.module.ts
EventEmitterModule.forRoot()

// events.service.ts — emit after RSVP
this.eventEmitter.emit('rsvp.created', { userId, eventId, organizerId });

// notifications.service.ts — listen
@OnEvent('rsvp.created')
async handleRsvpCreated(payload: { userId: string, organizerId: string }) {
  await this.create({ recipientId: payload.organizerId, actorId: payload.userId });
}
```

### Custom repository pattern

```typescript
@Injectable()
export class EventsRepository {
  constructor(private prisma: PrismaService) {}

  async findPublishedNearLocation(lat: number, lng: number, radiusKm: number) {
    // complex geo query lives here, not in the service
    return this.prisma.$queryRaw`
      SELECT * FROM events
      WHERE status = 'PUBLISHED'
      AND ST_DWithin(location_point, ST_MakePoint(${lng}, ${lat})::geography, ${radiusKm * 1000})
    `;
  }
}
```

### Health checks

```bash
npm install @nestjs/terminus
```

```typescript
@Controller('health')
export class HealthController {
  constructor(private health: HealthCheckService,
              private db: PrismaHealthIndicator) {}

  @Get()
  @HealthCheck()
  check() {
    return this.health.check([
      () => this.db.pingCheck('database'),
    ]);
  }
}
// GET /health → { status: 'ok', info: { database: { status: 'up' } } }
```

### Config validation on startup

```bash
npm install joi
```

```typescript
// app.module.ts
ConfigModule.forRoot({
  isGlobal: true,
  validationSchema: Joi.object({
    DATABASE_URL:       Joi.string().required(),
    JWT_ACCESS_SECRET:  Joi.string().min(32).required(),
    JWT_REFRESH_SECRET: Joi.string().min(32).required(),
    PORT:               Joi.number().default(3000),
    NODE_ENV:           Joi.string().valid('development', 'production', 'test'),
  }),
})
```

### Idempotency — safe to call multiple times

```typescript
// ❌ throws ConflictException if called twice
await prisma.follow.create({ data: { followerId, followingId } });

// ✅ safe to call multiple times
await prisma.follow.upsert({
  where: { followerId_followingId: { followerId, followingId } },
  create: { followerId, followingId },
  update: {},  // empty update = do nothing if exists
});
```

## About this lesson
<!-- bite: 1124abe5-6efe-4266-904a-cb20fcb399fa -->

Part 22 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
