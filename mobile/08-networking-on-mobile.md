---
id: f208c0d8-f752-478c-af4c-2c004c483447
---

# Networking on Mobile

**Networking on mobile is how a phone app talks to servers over the internet.**

## What networking on mobile is
<!-- bite: 92eeccde-ad26-4fb3-8c59-3124748986a7 -->

Why is a phone's connection harder than a server's? On a phone the connection is slow, drops in lifts and tunnels, may cost the user data, and uses battery every time it wakes up.

## Think of it like this
<!-- bite: a689c4ab-6422-4889-9d2a-6b20b5b6b261 -->

Server-to-server, the network is fast and reliable. **On a phone it's none of those things.**

Latency is hundreds of milliseconds. The connection dies in lifts and tunnels. The user may be paying per megabyte. And the radio itself **costs battery every time you wake it up** — which is why *when* you make requests matters as much as *what* you send.

## The constraints
<!-- bite: 7e61f20b-72cd-4612-9997-498657d62ebe -->

**Latency dominates.** A cellular round trip is typically 50–300ms; on a poor connection, seconds. **Chattiness is the enemy** — five sequential requests is five round trips, and the user feels every one. One request returning what the screen needs beats five tidy ones.

**The radio has a tail.** Waking the cellular radio keeps it in a high-power state for **seconds after** your transfer finishes. **Ten small requests spread over a minute cost far more battery than one batch** — this is the single most counterintuitive fact about mobile networking, and it's why batching matters more here than anywhere else.

**Bandwidth may be metered.** Both platforms expose whether the connection is metered. **Respect it** — defer large downloads to Wi-Fi.

**Connectivity is not binary.** "Connected to Wi-Fi" doesn't mean "has internet" — captive portals in hotels and airports return login pages for every request. **Check for actual reachability**, not just an interface being up.

## Practical rules
<!-- bite: 7a1730c0-0842-497f-86b0-f40a7111818a -->

**1. Batch and coalesce.** Combine requests. Debounce user-triggered ones (search-as-you-type is the classic offender). Let the background scheduler batch your syncs → [[mobile/10-background-work-and-push|background work]].

**2. Compress everything.** Gzip/Brotli on responses. **Prefer efficient formats for large payloads** — Protobuf or MessagePack over JSON when size matters.

**3. Paginate, always.** Cursor-based, not offset — data shifts between requests and offset pagination duplicates or skips rows.

**4. Right-size images. This is usually the biggest win available.** Serve device-appropriate resolutions; use modern formats (WebP, AVIF); never download a 4000px image for a 200px thumbnail. **Images are typically the majority of an app's bytes**, and fixing them is often a one-day change with a large measured effect.

**5. Timeouts, retries, backoff.** Short connect timeouts, longer read timeouts. **Retry only idempotent requests**, with exponential backoff and **jitter** — without jitter, every device retries simultaneously when your server recovers and knocks it over again → [[backend/08-cross-cutting/index|retries]].

**6. Cancel work the user walked away from.** Both platforms tie request scopes to lifecycle. Use them.

## The libraries
<!-- bite: e0ab8c8b-9e24-47b5-bcd9-8016cd74eece -->

| Platform | Standard |
|---|---|
| **Android** | **Retrofit + OkHttp** (+ kotlinx.serialization), or Ktor Client |
| **iOS** | **URLSession** (`async/await`), or Alamofire |
| **Flutter** | Dio, or `http` |
| **React Native** | `fetch` + TanStack Query |
| **Images** | **Coil** (Android), **Kingfisher**/AsyncImage (iOS) — use one; they handle caching, downsampling and cancellation |

## API design for mobile clients
<!-- bite: 7ee081c5-e19c-4a82-8680-9872822bcac5 -->

**Old app versions live for years**, so:

- **Version your API and never break old clients.** Add fields, don't remove or repurpose them
- **Clients must ignore unknown fields.** Both major serialisation libraries can be configured to do this; **make sure yours is**, or adding a field crashes every existing install
- **Give the client one call per screen where you can.** BFF (backend-for-frontend) or GraphQL exist largely for this — **round trips are the cost, not bytes**
- **Ship a "minimum supported version" endpoint** so you can force an upgrade when you must → [[mobile/13-release-and-distribution|release]]
- **Return structured, actionable errors** — a code the app can branch on, plus a message it can show

## Security on the wire
<!-- bite: 60be8d03-643e-4705-b995-518125f77084 -->

- **HTTPS only.** Both platforms block cleartext by default now — **do not add an exception to "make it work in dev"**, because that exception ships
- **Certificate pinning** is defence against a compromised CA or a user-installed root cert. **It's a real trade** — a pin that outlives its certificate **bricks your app** for everyone until they update. Pin the intermediate, ship backup pins, and have a kill switch. **Many teams shouldn't do this**
- **No secrets in the app.** An API key in your binary is public — anyone can extract it → [[mobile/12-security-on-device|security]]
- **Don't log request bodies** in release builds. Tokens end up in logs

## Testing for bad networks
<!-- bite: 669d7560-cb64-4141-9405-47ce56ef9073 -->

**Your office Wi-Fi is lying to you.** Deliberately test on:

- **Network Link Conditioner** (iOS/macOS) — simulate 3G, high latency, packet loss
- **Android emulator network profiles**, or `adb shell svc data disable`
- **Airplane mode mid-request** — the case that finds the most bugs
- **Captive portal** — connect to a hotel-style network

**Test these on every screen that loads data.** "What happens on a bad connection" is the most common untested path in mobile, and it's the everyday experience for a large share of users → [[mobile/07-data-and-offline-first|offline-first]].

## Key insight
<!-- bite: 06509e98-e367-4477-abbe-e2ff0cfea4e1 -->

**On mobile the expensive thing is the round trip and the radio wake-up, not the bytes** — so batching, caching and fewer-but-larger requests beat the tidy, chatty API design that works fine server-to-server. Design the API for the screen, not for the resource model.

## Related
<!-- bite: a26f4ca8-54e7-4eb1-a904-4116e86cd887 -->
- [[mobile/07-data-and-offline-first|offline-first]] — where responses go
- [[mobile/11-performance-and-battery|performance and battery]] — the radio tail
- [[networking/index|networking]] — TCP, TLS and HTTP properly
- [[backend/03-api-engineering/index|API design]] — the other side of this contract

## About this lesson
<!-- bite: 4cd1f8a2-ae26-4abf-ae4d-66234890cadc -->

**Level:** Intermediate. **Covers:** designing for a network that is slow, expensive, metered and frequently absent.

*Source: [reference] — Aug 2026.*
