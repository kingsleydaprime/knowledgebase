---
id: 2ad9c282-bf4a-4890-b347-8e91fbd905a7
---

# Permissions and Privacy

**Permissions are the user's approval that an app needs before it can use things like the camera, contacts or location.**

## What a permission is
<!-- bite: 028e00c6-aa18-40fa-a9de-7a706b45ecb7 -->

Can an app just use your camera? You have seen the pop-up that asks "Allow this app to use your location?".

The user can say no, so the app has to keep working when they do.

## Think of it like this
<!-- bite: c505716a-9d5d-45e6-be9a-22db14d88781 -->

Your app cannot read contacts, use the camera, or know where the user is **unless they agree**. They're asked, in a system dialog you don't control, and they can refuse — or grant it once, or grant a blurry version of it.

**Every permission-dependent feature needs a working "they said no" path.** That's not defensive programming; it's the common case.

## How to ask
<!-- bite: 5c6c80d0-6612-4228-8cdf-f4502c0da6d7 -->

**The single most effective technique: explain *before* you trigger the dialog.**

```text
BAD:   app launches → 4 permission dialogs → user denies all → app is useless

GOOD:  user taps "Find nearby"
         → your own screen: "We use your location to show shops near you.
            We don't store it." [Not now] [Continue]
              → THEN the system dialog
```

**Why it matters so much:** on iOS, a denial is close to permanent — the dialog does not appear again, and recovery requires talking the user into Settings. **You get one ask.** Priming it with context routinely doubles acceptance.

**The rules:**
- **Ask in context, at the moment the feature needs it** — never in a launch sequence
- **Explain the benefit to them**, not the requirement on you
- **Handle denial gracefully.** Manual entry instead of location; upload instead of camera
- **Never nag.** Repeated prompting is a store violation, and users uninstall
- **If they've denied, deep-link to Settings** — and only when they ask for the feature again

## The permission tiers people miss
<!-- bite: 187fe49d-168c-4f73-90d2-07270431f701 -->

Both platforms have moved from yes/no to something more granular, and code written for the old model breaks:

- **"Only this once"** (both) — you get the permission for one session. **It will be revoked.** Re-check every time; never cache the answer
- **Approximate location** (Android 12+, iOS) — the user can grant *coarse* location. **Your "find nearby" feature must work with a ~2km radius**
- **Selected photos** (iOS 14+, Android 14+) — the user picks specific photos rather than granting the library. **Your gallery picker must handle a partial library**
- **Background location** is a **separate, later, harder** grant, requires the foreground one first, and gets extra store review scrutiny
- **Notifications require permission on both platforms now** (Android 13+ joined iOS). **Don't ask on first launch** — ask when there's something worth being notified about

## Privacy labels and declarations
<!-- bite: 81bc2fd9-c95b-42bb-bdac-7d50fc31e932 -->

Both stores require you to declare what you collect, and **being wrong is a rejection or a removal.**

- **Apple: Privacy Nutrition Labels** plus **privacy manifests** — and third-party SDKs must supply their own. **Apple also requires a declared reason for certain APIs** (file timestamps, disk space, `UserDefaults`) that were being abused for fingerprinting
- **Google: the Data Safety section**, similarly detailed

**The consequence that catches teams out: your SDKs collect data, and it's your declaration.** An analytics or ad SDK you added in an afternoon changes what you must declare. **Audit your dependencies** — an abandoned SDK quietly shipping data is both a compliance problem and a security one.

**Tracking:** Apple's **App Tracking Transparency** requires an explicit prompt before tracking across apps, and **the large majority of users decline.** Plan attribution around that rather than fighting it.

## Data minimisation
<!-- bite: 904e3274-f454-4692-9601-9a253140221a -->

The rule that solves most of this:

> **Don't collect it and you don't have to declare it, secure it, or breach it.**

- **Ask what each field is for.** Most sign-up forms collect things nobody uses
- **Prefer on-device processing.** Both platforms have capable on-device ML — it's faster, works offline, and is a genuine privacy claim
- **Set a retention period** and honour it
- **Don't log personal data.** Crash reports and analytics leak more PII than most teams realise
- **Support deletion.** Both stores now **require an in-app account-deletion route** if you support account creation. This is enforced

## The legal layer
<!-- bite: 46e4e1ed-1713-407b-a69a-37589926cbe4 -->

GDPR (EU/UK), CCPA (California), and a growing list elsewhere — including **Nigeria's NDPA** and similar regimes across Africa and Asia. The common obligations:

- **A lawful basis** for processing
- **Real consent** — freely given, specific, revocable. **Pre-ticked boxes and "consent" walls that offer no genuine choice do not qualify**
- **Access and deletion rights**
- **Breach notification**, usually within 72 hours
- **Children's data** is a stricter category — COPPA, and both stores' family policies. **If your app might attract under-13s, get advice**

**Not legal advice** — but "we're a small app" is not a defence, and the store policies enforce much of this regardless of jurisdiction.

## Key insight
<!-- bite: db901e8f-9998-4b3d-bb89-0bd73fef7535 -->

**Permissions are a UX problem before they're a technical one.** The code is a few lines; whether users say yes depends entirely on whether you asked at a moment when the reason was obvious. And since a denial is close to permanent on iOS, **the priming screen you write before the system dialog is some of the highest-leverage UI in the app.**

## Related
<!-- bite: cd8198da-c720-4681-b549-8c0539c370df -->
- [[mobile/12-security-on-device|security on device]] — protecting what you did collect
- [[mobile/13-release-and-distribution|release]] — where declarations get checked
- [[cybersecurity/10-protecting-yourself/07-your-privacy-footprint|your privacy footprint]] — the user's side of this
- [[cybersecurity/08-governance-risk-and-compliance/index|governance and compliance]]

## About this lesson
<!-- bite: 9179fde3-ae29-49cc-b710-dd3ec70ae7d0 -->

**Level:** Intermediate. **Covers:** the user can say no, the stores enforce rules, and both have teeth.

*Source: [reference] — Aug 2026. Not legal advice.*
