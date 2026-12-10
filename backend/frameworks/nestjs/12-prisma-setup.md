---
id: 81c30995-7061-4320-aa26-49df61d560bf
---

# Prisma Setup

## Prisma Setup (v7+)
<!-- bite: 1c60d9fc-9320-42fa-ae9a-40c0d4380c25 -->

Prisma 7 changed how configuration works. The connection URL no longer goes in schema files.

### 1. Initialize Prisma

```bash
npx prisma init
# creates prisma/ folder and .env with DATABASE_URL
```

### 2. Create prisma.config.ts at project root

```typescript
// prisma.config.ts
import path from 'node:path'
import { defineConfig } from 'prisma/config'

export default defineConfig({
  schema: path.join('prisma', 'schema.prisma'), // single file
  // OR for multi-file schema:
  // schema: path.join('prisma', 'schema'),
  datasource: {
    url: process.env.DATABASE_URL,
  },
})
```

> **Warning:** Do NOT put a datasource block in schema.prisma anymore. Prisma 7 throws an error if you do.

### 3. Set up base.prisma (generator only)

```prisma
// prisma/schema/base.prisma (if using multi-file)
generator client {
  provider     = "prisma-client-js"
  output       = "../../src/generated/prisma"
  moduleFormat = "cjs"  // required — prevents ESM/CJS conflict
}
```

> **Critical:** The `moduleFormat = "cjs"` is critical. Without it you get `exports is not defined` at runtime because NestJS is CommonJS but Prisma 7 defaults to ESM output.

### 4. PrismaService

```typescript
// src/shared/prisma/prisma.service.ts
import { PrismaClient } from '../../generated/prisma/client';
import { PrismaPg } from '@prisma/adapter-pg';
import { Pool } from 'pg';

@Injectable()
export class PrismaService extends PrismaClient
  implements OnModuleInit, OnModuleDestroy {

  constructor() {
    const pool = new Pool({
      connectionString: process.env.DATABASE_URL!,
      ssl: { rejectUnauthorized: false }, // needed for Aiven/managed DBs
    });
    const adapter = new PrismaPg(pool);
    super({ adapter });
  }

  async onModuleInit() { await this.$connect(); }
  async onModuleDestroy() { await this.$disconnect(); }
}
```

### 5. PrismaModule — mark @Global()

```typescript
@Global()  // makes PrismaService available everywhere — import once in AppModule
@Module({
  providers: [PrismaService],
  exports: [PrismaService],
})
export class PrismaModule {}
```

### 6. Add to .gitignore

```text
src/generated/   # regenerated with: npx prisma generate
.env
```

### 7. Common Prisma commands

```bash
npx prisma validate                      # check schema for errors before migrating
npx prisma migrate dev --name init       # create + apply migration in development
npx prisma generate                      # regenerate TypeScript client after schema changes
npx prisma migrate deploy                # apply pending migrations in production (no new migration created)
npx prisma studio                        # open a visual database browser at localhost:5555
npx prisma db seed                       # run your seed file to populate default data
```

**`migrate dev` vs `migrate deploy`:**
- `migrate dev` — creates a new migration file from your schema changes and applies it. For development only.
- `migrate deploy` — only applies migration files that already exist. Never creates new migrations. Use in production/CI.

> **Warning:** After any schema change always run `npx prisma migrate dev` then `npx prisma generate`. Skipping generate means your TypeScript types are stale.

## About this lesson
<!-- bite: 22ba10db-fe1d-4cd4-b82c-d50e5b7ebdf6 -->

Part 2 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
