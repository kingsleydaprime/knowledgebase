---
id: 5e413b9c-bfc2-4c26-9506-64ccf58a9e14
kind: interview-bank
---

# Mobile Interview Questions: The Round

These questions check whether you've shipped an app to real phones: whether you've dealt with the app being killed in the background, whether you think about battery, network and memory by default, whether you know the client can't be trusted, and whether you're calm rather than tribal about frameworks.

## Lifecycle

### Coming back after an hour
<!-- q: interview id="7e98f6eb" level="intermediate" hot="2" -->

What happens when the user puts your app in the background and comes back an hour later?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The OS may have killed the process completely, so the return is a cold start.
- The app must restore its state so it looks as though nothing happened.
- State lasts for three different lengths of time: `remember` or `@State` survives a redraw; a `ViewModel` or `@StateObject` survives a configuration change; only persisted state survives the process being killed.
- Naming all three separately is the sign of someone who has shipped an app.

**Follow-up:** How do you test that your app survives being killed?

**Detail worth adding:** Turn on "Don't keep activities" in Android's developer options, or kill the process with `adb shell am kill <package>` while it's in the background. Swiping the app away isn't the same: that's the user closing it, which behaves differently. Keep the setting on during development, not as a check before release, because this bug class only appears in the wild.

**Revise:** [[mobile/03-the-app-lifecycle|The App Lifecycle]].

</details>

### ViewModel and SavedStateHandle
<!-- q: interview id="1bc2d32c" level="intermediate" hot="1" -->

Why does Android have both `ViewModel` and `SavedStateHandle`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- They solve different problems.
- A `ViewModel` survives configuration changes (rotation, dark mode, split-screen) but dies with the process.
- `SavedStateHandle` is saved by the system and survives the process being killed.
- But it's small: it's for IDs, query text and scroll positions, not for your data.

**Follow-up:** So after process death, how does the screen get its data back?

**Detail worth adding:** The `SavedStateHandle` holds just enough to find it, such as the order ID. The new `ViewModel` reads that ID and loads the order from the local database (or the network if needed). Small keys in saved state, real data in persistent storage.

**Revise:** [[mobile/03-the-app-lifecycle|The App Lifecycle]], [[mobile/05-state-and-architecture|State and Architecture]].

</details>

## Architecture

### Where state lives
<!-- q: interview id="3c5f1544" level="intermediate" hot="2" -->

Where does state live in your app?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The UI holds no state of its own; it draws what it's given and sends events up.
- A ViewModel holds the screen's UI state and handles its events.
- A repository is the single source of truth for each kind of data.
- Data flows down, events flow up.
- The UI observes the local database, never the network; the network's only job is to update the database.

**Follow-up:** What does "the UI never observes the network" buy you?

**Detail worth adding:** Three things at once: offline support (the database is always there), instant launches (show what's stored, then refresh), and a UI that can't spin forever, because it always has something to show. It's the single decision that makes an app feel solid on a bad network.

**Revise:** [[mobile/05-state-and-architecture|State and Architecture]], [[mobile/07-data-and-offline-first|Data and Offline-First]].

</details>

### Loading, error and empty states
<!-- q: interview id="70542d7e" level="intermediate" hot="1" -->

How do you model loading, error and empty states on a screen?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One sealed type or enum, such as `Loading`, `Success(items)` and `Error(message)`, not four booleans.
- Four booleans make sixteen combinations, most of them nonsense, and you'll eventually draw a spinner over an error over old data.
- `Success(emptyList())` is its own state and needs its own UI: "loaded, and there's nothing" isn't "loading".
- A permanent spinner on empty results is the classic version of that bug.

**Follow-up:** A snackbar shows twice after the user rotates the phone. Why, and how do you fix it?

**Detail worth adding:** The message was modelled as state, so when the UI is recreated and collects the state again, it shows again. A one-off event should be a one-off: send it through a `Channel` or `SharedFlow`, or keep it in state that the UI explicitly marks as consumed and clears.

**Revise:** [[mobile/05-state-and-architecture|State and Architecture]].

</details>

## Offline and networking

### An app that works offline
<!-- q: interview id="c0a50c91" level="advanced" hot="2" -->

Design an app that works offline.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The local database is the source of truth, the UI observes it, and a sync layer keeps it up to date.
- Writes go to the database at once (optimistically) and into an outbox table, not memory, because memory doesn't survive the process being killed.
- The sync layer sends the outbox with retries, backoff, and a client-generated idempotency key so a retry never creates a duplicate.
- Conflict resolution is a deliberate choice.

**Follow-up:** Two devices edit the same note offline. What happens when they sync?

**Detail worth adding:** With last-write-wins, the default, one person's edit silently disappears. That's usually fine and occasionally destroys someone's work, so choose it on purpose. Alternatives: the server wins, merge field by field, or a CRDT that merges both edits. The right one depends on what the data means.

**Revise:** [[mobile/07-data-and-offline-first|Data and Offline-First]].

</details>

### Batching requests and the battery
<!-- q: interview id="a9a3f5a3" level="intermediate" hot="1" -->

Why batch network requests on mobile?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Latency and round trips dominate on mobile networks, so a chatty app is slow.
- Waking the cellular radio keeps it in a high-power state for seconds *after* the transfer finishes (the "radio tail").
- So ten small requests spread over a minute cost far more battery than one batch.
- The cost is in the wake-ups, not the bytes.

**Follow-up:** How would you apply that to analytics events?

**Detail worth adding:** Queue events on the device and send them together: when the app goes to the background, when the queue reaches a size, or when another request is already waking the radio. Never send one request per tap. The same idea is why the OS batches background work for you.

**Revise:** [[mobile/11-performance-and-battery|Performance and Battery]], [[mobile/08-networking-on-mobile|Networking on Mobile]].

</details>

### Changing an API that apps use
<!-- q: interview id="d2e9086e" level="intermediate" hot="1" -->

Your API adds a new field to a response. What breaks in the mobile app?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing, if the app ignores fields it doesn't know.
- Everything, if its parser is strict and fails on unknown fields.
- Old app versions stay installed for years, because people don't update.
- So the API can add, but never remove or change the meaning of a field.

**Follow-up:** You really need to remove a field. How?

**Detail worth adding:** Stop the app reading it first, ship that version, and wait until analytics show almost nobody runs older versions (or force an update). Only then remove it from the API. Version the API if the change is large. Mobile is the place where "deploy" doesn't mean everyone has the new code.

**Revise:** [[mobile/08-networking-on-mobile|Networking on Mobile]].

</details>

## Performance

### Janky scrolling
<!-- q: interview id="8e1c56fe" level="intermediate" hot="2" -->

The app stutters when scrolling a list. How do you diagnose it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Profile first; don't guess.
- Look for work on the main thread: disk reads, JSON parsing, image decoding.
- Check the list is lazy and its items have stable keys.
- Check the size of the images being shown.

**Follow-up:** Why is image decoding so often the cause?

**Detail worth adding:** A 4000×3000 photo is about 48 MB once decoded (4 bytes per pixel), whatever its file size. A few of those in a list is an out-of-memory crash, not just stutter. Downsample to the size it's shown at before decoding, which image libraries like Coil, Glide and Kingfisher do for you.

**Revise:** [[mobile/11-performance-and-battery|Performance and Battery]].

</details>

### A slow cold start
<!-- q: interview id="512c0893" level="intermediate" hot="1" -->

Cold start takes 4 seconds. Where do you look?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Work done when the app starts: every SDK initialised eagerly adds directly to the time.
- A network call that blocks the first screen.
- Disk reads or writes on the main thread.
- Render cached data immediately and refresh after; never block the first screen on the network.

**Follow-up:** Is there anything that speeds up an Android cold start without code changes?

**Detail worth adding:** Baseline Profiles: a list of the code paths used at start-up that the system compiles ahead of time, often giving 20–30% faster starts. After that, defer SDK initialisation until the SDK is first needed.

**Revise:** [[mobile/11-performance-and-battery|Performance and Battery]].

</details>

### Declarative UI performance
<!-- q: interview id="76ffd1b4" level="intermediate" hot="1" -->

How does declarative UI (Compose, SwiftUI) cause performance problems?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The framework reruns your UI functions often.
- State placed high in the tree re-renders everything beneath it.
- One big state object at the root is the most common bug.
- Keep state narrow, lists lazy and keys stable, and never create objects inside the render body.

**Follow-up:** How would you find which parts are re-rendering too much?

**Detail worth adding:** Use the platform's tools: Compose's recomposition counts in Layout Inspector, or SwiftUI's `_printChanges()` and Instruments. They show which views rerun and why, so you can move state down to the smallest part that needs it.

**Revise:** [[mobile/04-declarative-ui|Declarative UI]].

</details>

## Platform and security

### Background limits
<!-- q: interview id="89e3b69e" level="intermediate" hot="1" -->

What can't your app do in the background?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Run continuously.
- Poll often.
- Guarantee that work runs at a particular time.
- You describe the work; the OS decides when to run it, batched and delayed.

**Follow-up:** Your sync relies on WorkManager running every 15 minutes. Why is that risky on Android?

**Detail worth adding:** Some manufacturers (Xiaomi, Huawei, OnePlus and others) kill background work in ways that break Android's documented behaviour. So never let correctness depend on background execution: sync when you can, and always sync when the app comes to the foreground.

**Revise:** [[mobile/10-background-work-and-push|Background Work and Push]].

</details>

### A denied permission
<!-- q: interview id="0c31cf99" level="intermediate" hot="1" -->

How do you handle a user denying a permission?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The feature degrades but still works, for example typing an address instead of using location.
- Before the system dialog, show your own screen explaining why you need it.
- Respect the finer choices users now have: "only this once", approximate location, selected photos only.
- Ask at the moment the feature is used, not at launch.

**Follow-up:** Why is the explanation screen so important on iOS?

**Detail worth adding:** On iOS you get one system prompt. After a denial, the only way back is to talk the user into opening Settings and switching it on themselves. So the screen you show *before* the system prompt is the highest-leverage screen in the whole flow.

**Revise:** [[mobile/09-permissions-and-privacy|Permissions and Privacy]].

</details>

### Storing a token
<!-- q: interview id="35d95aa4" level="intermediate" hot="2" -->

Where do you store an auth token on a phone?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- In the Keychain on iOS or the Keystore on Android.
- Never in `UserDefaults` or SharedPreferences, which are plain files.
- Hardware-backed keys (Secure Enclave, StrongBox) can never be extracted, even from a rooted phone.
- Such keys can be set to need biometrics before use.

**Follow-up:** How should biometric login work, and what's the common mistake?

**Detail worth adding:** The fingerprint or face check should unlock a key held in secure hardware, which then decrypts the token. The mistake is setting a boolean "biometricPassed = true" that the app checks: an attacker patches the boolean and walks in.

**Revise:** [[mobile/12-security-on-device|Security on Device]].

</details>

### An API key in the app
<!-- q: interview id="fa0e653a" level="intermediate" hot="1" -->

Can you put an API key in the app?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Anything in the app is public: it can be extracted in minutes, obfuscated or not.
- Either proxy the call through your server, which keeps the key, or restrict the key on the provider's side and treat it as public.
- The general rule: the app is untrusted, and the server enforces.
- Price calculations, permission checks and receipt validation done on the device can all be bypassed.

**Follow-up:** How must in-app purchase receipts be validated?

**Detail worth adding:** Server to server. The app sends the receipt to your server, and your server checks it with Apple or Google before granting anything. If the app checks the receipt itself, a patched app simply says "valid".

**Revise:** [[mobile/12-security-on-device|Security on Device]].

</details>

## Release and judgement

### Shipping a crash
<!-- q: interview id="7da7f751" level="intermediate" hot="1" -->

You shipped a version that crashes. What now?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- There's no rollback: installed copies stay installed.
- Halt the staged rollout so no more people get it.
- Switch the broken feature off with remote config, if it's behind a flag.
- Ship a fix through app review, asking for an expedited review if needed.

**Follow-up:** Which two switches do you need to build *before* you need them?

**Detail worth adding:** Feature flags and a forced-update check. The forced update can't be added later, because the users you need to reach are on the version that lacks it. Both must ship in your first release.

**Revise:** [[mobile/13-release-and-distribution|Release and Distribution]].

</details>

### Native or cross-platform
<!-- q: interview id="b1068006" level="intermediate" hot="2" -->

Native or cross-platform: which would you choose?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It depends on the team and on how platform-specific the app is.
- A React team ships React Native faster than it learns two native stacks.
- Deep OS integration (widgets, watch apps, CarPlay, heavy camera work) argues for native.
- Cross-platform saves roughly 60–70% of the work, not 50%: you still test on both, handle platform differences and manage two store submissions.
- React Native's "slow bridge" criticism is out of date since the New Architecture.

**Follow-up:** What is the interviewer really testing?

**Detail worth adding:** Calibration: whether you can name a real cost of the option you prefer. Confident tribalism in either direction sounds like someone who hasn't thought about it.

**Revise:** [[mobile/14-native-vs-cross-platform|Native vs Cross-Platform]].

</details>

## Related

- [[mobile/index|The mobile course]] · [[mobile/projects|Projects]]
- [[mobile/03-the-app-lifecycle|The lifecycle]]: the most-asked area
- [[INTERVIEW|Interview Prep Index]]
