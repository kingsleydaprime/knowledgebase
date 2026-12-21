---
id: 97b8ee8a-66b4-46c6-b247-f33e25adb22f
---

# Database Design Patterns

**Database design patterns are the habits that keep a NestJS app's data easy to query and safe to change as it grows.**

## What these patterns are
<!-- bite: f848b44c-2cf0-48ed-bb1b-c9e66eb057ae -->

What goes wrong in a schema? Usually a shortcut that looked harmless, like storing an array in a column. Each pattern shows the wrong way beside the right one.

## DB Design Patterns
<!-- bite: ee6e7aed-4300-428e-a710-003649a837a5 -->

### Never store arrays as columns

```typescript
// ❌ wrong — array column, can't query, can't scale
model User {
  followers String[]  // array of user IDs
}

// ✅ correct — join table, fully queryable
model Follow {
  followerId   String
  followingId  String
  createdAt    DateTime  @default(now())

  @@unique([followerId, followingId])
}
```

### Polymorphic tables — one table for many targets

```prisma
model Like {
  userId      String
  targetType  LikeTarget  // EVENT | POSTCARD
  targetId    String      // polymorphic FK

  @@unique([userId, targetType, targetId])
  @@index([targetType, targetId])
}
```

### Self-referencing models — comment threads

```prisma
model Comment {
  id        String   @id
  parentId  String?  // null = top-level comment

  parent   Comment?  @relation("CommentReplies", fields: [parentId], references: [id])
  replies  Comment[] @relation("CommentReplies")
  // named relation required because it's self-referencing
}
```

### Counter cache — never COUNT(*) on hot data

```typescript
// ❌ expensive — COUNT on every feed load
SELECT COUNT(*) FROM likes WHERE post_id = $1

// ✅ denormalized counter
// store likeCount on the record, increment/decrement atomically
await this.prisma.postcard.update({
  where: { id: targetId },
  data: { likeCount: { increment: 1 } },
});
```

### Soft delete

```prisma
model Post {
  deletedAt  DateTime?  // null = active, set = deleted at X
}
```

```typescript
// all queries filter soft-deleted records
await prisma.post.findMany({ where: { deletedAt: null } })
```

### Symmetric relationship ordering

```typescript
// enforce ordering so UNIQUE constraint prevents duplicates
const [userAId, userBId] = userId < dto.userId
  ? [userId, dto.userId]
  : [dto.userId, userId];
```

### JSONB for flexible schema

```prisma
model Game {
  gameType  GameType
  config    Json     // shape depends on gameType
}
// TRIVIA:  { questions: [...], timePerQuestion: 20 }
// PUZZLE:  { words: [...], timePerWord: 30 }
```

## About this lesson
<!-- bite: e93028c3-5384-4188-82c2-797155910189 -->

Part 19 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
