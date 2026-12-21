---
id: 805261f4-be84-4327-a9f6-5f6d30dac2c8
---

# Folder Structure and Modules

**Folder structure and modules are how a NestJS project is laid out: one module per feature, each in its own folder.**

## What the folder structure is
<!-- bite: 09f2d1fd-62b2-418d-9f2c-af142afe17f6 -->

Where does each file go?

| Folder | What goes here | Rule |
|--------|---------------|------|
| `modules/` | Feature modules — auth, users, events | One folder per domain. If it has business logic, it's a module. |
| `shared/` | Injectable infrastructure — PrismaModule, RedisModule, StorageModule | Has a `.module.ts`. Mark `@Global()` if used everywhere. |
| `common/` | NestJS mechanics — guards, interceptors, filters, pipes, decorators, types | No business logic. Plugs into the NestJS request pipeline. |
| `utils/` | Pure functions — slug, geo, hash, pagination helpers | Zero NestJS dependency. No `@Injectable()`. |
| `config/` | Environment config files using `registerAs()` | One file per concern. |
| `workers/` | BullMQ job processors | Not part of the HTTP cycle. |

### Inside each feature module

```text
events/
  events.module.ts      ← wires everything together
  events.controller.ts  ← HTTP layer only, calls service
  events.service.ts     ← all business logic and DB calls
  events.service.spec.ts
  dto/
    create-event.dto.ts
    update-event.dto.ts
```

## Modules
<!-- bite: 29d4ca6e-7ef4-48ca-bfdf-933ab5cdcb03 -->

A module is a self-contained unit of your application. Every feature lives in a module. NestJS uses modules to manage dependency injection.

```typescript
@Module({
  imports: [OtherModule],         // modules this module depends on
  controllers: [EventsController], // HTTP handlers
  providers: [EventsService],      // services available inside this module
  exports: [EventsService],        // services other modules can use
})
export class EventsModule {}
```

### When to export a service

Export a service when another module needs to call its methods.

```typescript
// users.module.ts
@Module({
  providers: [UsersService],
  exports: [UsersService],  // ← export it
})

// messaging.module.ts
@Module({
  imports: [UsersModule],  // ← import the module (not the service directly)
  providers: [MessagingService],
})

// messaging.service.ts — now you can inject it
constructor(private usersService: UsersService) {}
```

> **Note:** You always import the **Module**, never the service directly. NestJS resolves which services are available based on what modules are imported.

### @Global() modules

Use `@Global()` for infrastructure that every module needs — database, Redis, config. Import it once in AppModule and it's available everywhere without re-importing.

## About this lesson
<!-- bite: 77ba3279-3162-4f45-bef9-717d854d0c29 -->

Part 3 of 23 of the old reference note *NestJS Personal Reference*, split by topic on 2026-12-10 and placed at the matching [[backend/frameworks/express/index|Express]] lesson, without re-checking the content. It is written as notes, not yet as a lesson to the standard.
