---
id: a4a8cbec-e89f-4a39-8be4-912e3413653e
---

# Monorepos

**A monorepo is one repository holding several apps and the code they share, such as an API, a worker and their common libraries.**

## What a monorepo is
<!-- bite: d95be8b2-91fc-467c-858c-870a306a5884 -->

One repository or many? When services share code and change together, keeping them in one repo saves you from publishing and versioning that shared code separately.

## Monorepos
<!-- bite: 13a50b0d-ea6d-4391-a11b-7085699e6fb2 -->

### When to use a monorepo

| Use monorepo when | Use separate repos when |
|------------------|------------------------|
| Multiple apps share the same DTOs/types | Teams are completely independent |
| A worker process and API share Prisma schema | Apps have different deployment cadences |
| Small to medium team working across all apps | Apps are in different languages |

### Convert existing project to monorepo

```bash
nest generate app worker-app     # adds a second app
nest generate app admin-api      # adds a third app
nest generate library shared     # adds a shared library
```

Structure becomes:

```text
apps/
  nextvibe-api/    ← your main API
  worker-app/      ← BullMQ workers as a separate app
libs/
  shared/          ← shared code imported by all apps
    src/
      dto/
      types/
      utils/
```

### Run each app separately

```bash
nest start nextvibe-api --watch
nest start worker-app --watch

nest build nextvibe-api
nest build worker-app
```

### Import from shared library

```typescript
import { CreateEventDto } from '@app/shared/dto/create-event.dto';
import { JwtPayload } from '@app/shared/types/jwt-payload.type';
```

## About this lesson
<!-- bite: 1acc6c91-d073-4e84-9603-801aade4e116 -->

Part 21 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
