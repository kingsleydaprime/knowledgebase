---
id: fa56bb99-b4bf-4ba4-9c60-a6111b047b5c
---

# Performance

**Performance work in a NestJS app is making the busiest paths fast, starting with caching hot data in Redis.**

## What performance work is
<!-- bite: c6d3d4c0-3fed-4774-a3fd-fbf9ea092072 -->

Where does a slow API spend its time? Usually waiting on the database. Caching hot data in Redis is the first fix to reach for.

## Performance
<!-- bite: 609a2c7a-3449-4615-98da-c74803c48ff3 -->

### Caching with Redis

```typescript
// In any service — cache hot data
async getVibeTags() {
  const cached = await this.redis.get('vibe-tags:all');
  if (cached) return JSON.parse(cached);

  const tags = await this.prisma.vibeTag.findMany();
  await this.redis.set('vibe-tags:all', JSON.stringify(tags), 3600);
  return tags;
}

// Cache invalidation — delete when data changes
await this.redis.del('vibe-tags:all');
```

### Async jobs with BullMQ

```typescript
// Don't do heavy work in the request cycle — queue it
await this.mediaQueue.add('process-image', { fileKey, postcardId });
return { status: 'processing' };  // respond immediately

// Worker picks it up separately
@Processor('media')
export class MediaWorker {
  @Process('process-image')
  async handle(job: Job) {
    // resize, optimize, update DB
  }
}
```

### Database performance checklist

| Rule | Why |
|------|-----|
| Index foreign keys | `@@index([userId])` on every FK column |
| Index sort columns | `@@index([createdAt])` if you ORDER BY it |
| Composite indexes for filters+sorts | `@@index([gameId, score])` for leaderboard queries |
| Use `select` not `include` when possible | Only fetch columns you need |
| Use `Promise.all()` for parallel queries | Don't await sequentially if queries are independent |
| Use transactions for multi-step writes | `prisma.$transaction()` ensures atomicity |
| Counter cache counts | Store `likeCount` on the record instead of COUNT(*) every time |

## About this lesson
<!-- bite: cb0ed5c9-466c-484b-bcda-23c0aefc055c -->

Part 14 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
