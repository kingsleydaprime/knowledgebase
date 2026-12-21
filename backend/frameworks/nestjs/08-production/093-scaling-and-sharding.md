---
id: 66d22fac-09bc-47c7-b921-3af30d74d4f5
---

# Scaling and Sharding

**Scaling is growing a NestJS backend to handle more users; sharding is splitting the database across machines once one isn't enough.**

## What scaling is
<!-- bite: 692a2922-547a-4dd2-a501-46248a94f731 -->

When does an app need more than one server? Scaling happens in stages, and each stage changes one thing as the user count grows.

## Scaling & Sharding
<!-- bite: a348c79d-cbde-4746-bd3f-9b6fff5464b4 -->

### The scaling journey

| Stage | Users | What changes |
|-------|-------|-------------|
| MVP | 0 – 10k | Single server, single DB, single Redis. PaaS (Render/Railway). Focus on shipping. |
| Growth | 10k – 500k | Add Postgres read replicas. Redis cluster. CDN for media. Horizontal API scaling. Redis adapter for WebSockets. |
| Scale | 500k – 5M | Extract hot services. PgBouncer connection pooling. Queue-based architecture everywhere. |
| Hyperscale | 5M+ | Database sharding. Multi-region. Microservices. Event sourcing. Dedicated infra team. |

### Read replicas

```bash
npm install @prisma/extension-read-replicas
```

```typescript
const prisma = new PrismaClient().$extends(
  readReplicas({
    url: [process.env.DATABASE_READ_URL_1, process.env.DATABASE_READ_URL_2],
  })
);
// reads automatically go to replicas, writes go to primary
```

### Horizontal scaling — what breaks and how to fix it

```text
Client → Load Balancer → [API instance 1]
                       → [API instance 2]
                       → [API instance 3]

1. WebSockets — users on different instances can't talk
   Fix: Redis pub/sub adapter (already implemented)

2. Rate limiting — each instance has its own counter
   Fix: Redis-backed throttler (already implemented)

3. In-memory cache — each instance caches independently
   Fix: use Redis for all caching (already implemented)
```

### Database sharding

```text
# Vertical partitioning — different tables on different DBs
DB1: users, follows, user_preferences   (identity data)
DB2: events, rsvps, check_ins           (event data)
DB3: messages, conversations            (messaging data)

# Horizontal sharding — same table split across DBs by shard key
DB1: events where organizer_id starts with 0-3
DB2: events where organizer_id starts with 4-7
DB3: events where organizer_id starts with 8-f

# Shard key rules:
# 1. High cardinality (userId is good, status is bad)
# 2. Queries should rarely cross shards
# 3. Don't shard prematurely — it's a last resort
```

### Message queues at scale

```text
MVP:    BullMQ + Redis       — fine up to ~10k jobs/day
Growth: RabbitMQ             — proper message broker, acks, dead letters
Scale:  Kafka                — distributed log, millions of events/second

NestJS supports all three natively.
Migration path: BullMQ → RabbitMQ → Kafka
Each step is a module swap, not a rewrite.
```

### Microservices with NestJS

```typescript
// main.ts of a microservice
const app = await NestFactory.createMicroservice(AppModule, {
  transport: Transport.REDIS,
  options: { host: 'localhost', port: 6379 },
});

// in the receiving microservice
@MessagePattern({ cmd: 'get_user' })
getUser(@Payload() id: string) {
  return this.usersService.findById(id);
}

// calling from the API gateway
return this.client.send({ cmd: 'get_user' }, userId);
```

> **Note:** The right time to extract a microservice: when one domain has genuinely different scaling requirements, has a separate team, or needs to be deployed independently. A well-structured modular monolith outperforms a badly designed microservice architecture every time.

---

*Written from experience building Nextvibe — kingsleydaprime*

## About this lesson
<!-- bite: 874faecf-bb72-4f78-982d-ac24001b5c6c -->

Part 23 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
