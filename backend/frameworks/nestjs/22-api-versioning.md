---
id: 399aefa1-a910-4cc9-8046-93c66d1e80a5
---

# API Versioning

## API Versioning
<!-- bite: fe2e5794-a00f-414b-bfa1-8f1bdd524111 -->

### URI versioning — running v1 and v2 side by side

```typescript
// main.ts — enable versioning
import { VersioningType } from '@nestjs/common';

app.enableVersioning({
  type: VersioningType.URI,
});

// v1 controller
@Controller({ path: 'events', version: '1' })
export class EventsControllerV1 {}
// routes: /v1/events

// v2 controller — new behaviour
@Controller({ path: 'events', version: '2' })
export class EventsControllerV2 {}
// routes: /v2/events
```

> **Tip:** Use `app.enableVersioning()` from day one. It's one line to add and saves a painful migration later.

## About this lesson
<!-- bite: 99e926b2-9694-4eb1-882d-76b06a94a2b2 -->

Part 12 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
