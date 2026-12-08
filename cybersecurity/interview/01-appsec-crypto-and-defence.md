---
id: 8d096f0b-b69c-4114-a1bd-31f82e71ff1b
kind: interview-bank
---

# Security Interview Questions: AppSec, Crypto and Defence

These questions check whether you understand *why* a fix works, not just its name: why parameterised queries make injection impossible, why encoding depends on context, why cloud makes SSRF so dangerous, and how you'd find an attacker already inside. Interviewers listen for the general rule behind each answer.

## Application security

### SQL injection and the right fix
<!-- q: interview id="4bf49653" level="intermediate" hot="2" -->

Explain SQL injection and the *correct* fix.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- User input is glued into a query, so the attacker's data is parsed as code: `' OR '1'='1` changes the query's meaning.
- The fix is parameterised queries (prepared statements): the query's structure goes to the database separately from the values, so a value can never be read as syntax.
- That makes injection structurally impossible; it isn't "escaping done well".
- Not fixes: escaping (charset tricks defeat it), blocklists of words like `DROP` (easily bypassed), and stored procedures that themselves build SQL from strings.

**Follow-up:** What general class of bug is SQL injection one example of?

**Detail worth adding:** Data being interpreted as code. XSS, command injection, template injection, XXE, unsafe deserialisation and prompt injection are the same bug in different interpreters. The fix always has the same shape: keep code and data separate at the interface, rather than trying to clean up a mixture of the two.

**Revise:** [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation and Output Encoding]], [[cybersecurity/06-attacks-and-threats/03-web-application-attacks|Web Application Attacks]].

</details>

### XSS
<!-- q: interview id="46bb08be" level="intermediate" hot="2" -->

Name the three types of XSS, and say how you actually prevent it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Stored: the payload is saved (in a comment, say) and served to everyone who views it; the worst impact.
- Reflected: the payload is in the request and echoed back, so the victim must follow a crafted link.
- DOM-based: never reaches the server; the page's own JavaScript writes attacker data into a sink like `innerHTML`.
- Prevent it by encoding output where it's used, and the right encoding depends on the context: HTML body, attribute, JavaScript, URL or CSS.
- Use a framework that encodes by default (React, Angular) and treat every escape hatch (`dangerouslySetInnerHTML`, `v-html`, `innerHTML`) as something to review.

**Follow-up:** What defences limit the damage if an XSS bug slips through anyway?

**Detail worth adding:** A strict Content Security Policy (nonce-based, no `unsafe-inline`) stops injected scripts from running, turning many XSS bugs from critical to unexploitable. `httpOnly` cookies stop a script stealing the session cookie directly. Neither replaces encoding; they're layers behind it.

**Revise:** [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|Input Validation and Output Encoding]], [[cybersecurity/04-web-security/04-security-headers-and-same-origin-policy/index|Security Headers and Same-Origin Policy]].

</details>

### CSRF and SameSite
<!-- q: interview id="94eeb19b" level="intermediate" hot="2" -->

What is CSRF, and why did `SameSite` cookies largely solve it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Browsers attach cookies to requests based on where they're going, whichever site started them.
- So a malicious page can make your browser send a state-changing request to your bank, cookie included; the attacker can't read the response, but the action happens.
- The classic defence is a synchroniser token: a random value per session that the form must send back, which another site can't read.
- `SameSite=Lax` is now the default in modern browsers, so cookies aren't sent on cross-site POSTs; with an `Origin` check, that covers most cases.

**Follow-up:** Is an API that uses an `Authorization: Bearer` header vulnerable to CSRF?

**Detail worth adding:** No. CSRF only works against credentials the browser attaches automatically: cookies, HTTP auth, client certificates. A bearer token set explicitly by your JavaScript isn't attached by anything on a cross-site request, so there's nothing to forge. Being able to draw that line is genuinely useful.

**Revise:** [[cybersecurity/04-web-security/02-secure-authentication|Secure Authentication]].

</details>

### SSRF in the cloud
<!-- q: interview id="af185095" level="intermediate" hot="2" -->

What's SSRF, and why is it so severe in cloud environments?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Server-side request forgery makes *your server* request a URL the attacker chooses.
- The server sits inside the network, so it can reach what the attacker can't: internal admin panels, databases, and the cloud metadata service at `169.254.169.254`, which historically handed out cloud credentials to anything that asked.
- So a harmless-looking webhook or image-fetch feature becomes a full cloud account takeover; Capital One (2019) is the classic case.
- Blocklists don't work: redirects, DNS rebinding, IPv6 forms and decimal or octal IP encodings all slip past them.

**Follow-up:** So how *do* you defend against it?

**Detail worth adding:** Allowlist the destinations you need; resolve the hostname, check the resolved IP isn't private, then connect to that exact IP (so DNS can't change between check and use); don't follow redirects without rechecking; turn on IMDSv2, which requires a session token and kills the metadata escalation in one setting; and filter outbound traffic at the network, because application checks will eventually be bypassed.

**Revise:** [[cybersecurity/09-cloud-security/03-the-cloud-attack-surface|The Cloud Attack Surface]], [[cybersecurity/06-attacks-and-threats/03-web-application-attacks|Web Application Attacks]].

</details>

### Securing a new web app
<!-- q: interview id="1f99f57d" level="intermediate" hot="2" -->

Walk me through securing a new web application from scratch.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Start with the trust boundaries (browser to API, API to database, API to third parties) and reason about what crosses each: that's threat modelling.
- Identity: strong password hashing, MFA, secure sessions, rate-limited login, no way to discover which accounts exist.
- Authorization on every request at the data layer (the IDOR defence), and server-side validation with parameterised queries and context-aware output encoding.
- Transport and headers: TLS everywhere with HSTS, secure cookie flags, CSP and `nosniff`; secrets in a secret manager, never in the repo.
- Dependencies scanned in CI with a patch routine, logging of auth events and authorization failures, and least privilege for the database user, cloud role and container.

**Follow-up:** Where do most real breaches actually come in?

**Detail worth adding:** Through a known vulnerability in code you didn't write: an unpatched dependency, framework or server. That's why dependency scanning and a regular patch routine matter as much as your own code review, and why you also scan git history for leaked credentials.

**Revise:** [[cybersecurity/07-security-operations/01-defensive-architecture|Defensive Architecture]], [[cybersecurity/08-governance-risk-and-compliance/04-third-party-and-supply-chain-risk|Third-Party and Supply-Chain Risk]].

</details>

## Cryptography

### Hashing, encryption and encoding
<!-- q: interview id="265b5371" level="intermediate" hot="1" -->

What's the difference between hashing, encryption and encoding, and when do you use each?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Encoding (base64, URL encoding) isn't security at all: a format change for safe transport, reversible by anyone.
- Hashing is one-way, for integrity and for storing passwords; passwords need a slow, memory-hard hash (Argon2id, scrypt, bcrypt), not a fast one like SHA-256.
- Encryption is two-way with a key, for confidentiality.
- To check a message's integrity and origin, use an HMAC, not a plain hash of `secret || message`, which is open to length-extension attacks.
- Encrypt with an AEAD mode (AES-GCM, ChaCha20-Poly1305), which gives confidentiality and integrity together.

**Follow-up:** Why does encryption without integrity cause problems?

**Detail worth adding:** An attacker can flip bits in the ciphertext and change the decrypted message in predictable ways, or watch how the server reacts to tampered messages, which is how padding-oracle attacks recover plaintext. And the rule to end on: don't implement crypto. Nearly every real failure is a usage mistake (reused nonces, ECB mode, hard-coded keys), so use a vetted high-level library like libsodium.

**Revise:** [[cybersecurity/05-cryptography/03-hashing-and-integrity|Hashing and Integrity]], [[cybersecurity/05-cryptography/06-cryptographic-attacks-and-best-practices|Cryptographic Attacks and Best Practices]].

</details>

## Risk and defence

### Vulnerability, threat and risk
<!-- q: interview id="3a3aa3bb" level="intermediate" hot="1" -->

What's the difference between a vulnerability, a threat and a risk?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A vulnerability is a weakness.
- A threat is an actor or event that could exploit it.
- Risk is likelihood times impact, and it's what you actually make decisions on.
- The distinction is how you prioritise: a critical bug in a part nobody can reach may be lower risk than a medium bug on your login page.

**Follow-up:** Why is sorting your work queue by CVSS score a mistake?

**Detail worth adding:** CVSS measures severity in general, not risk to *you*: it doesn't know whether the component is reachable, what data it touches or whether attackers are exploiting it. A queue sorted by CVSS fixes loud things while real exposure sits untouched. Saying so marks someone who has done remediation, not just scanning.

**Revise:** [[cybersecurity/08-governance-risk-and-compliance/01-risk-and-frameworks|Risk and Frameworks]].

</details>

### Defence in depth
<!-- q: interview id="9f7e0146" level="intermediate" hot="2" -->

What is defence in depth? Give a concrete example.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Layered controls, so that no single failure is fatal, because every control eventually fails.
- An SSRF example: allowlist URLs in the app, then check the resolved IP, then require IMDSv2 for metadata, then filter outbound traffic, then scope the cloud role to almost nothing, then alert on unusual metadata access.
- Any one layer can be bypassed; all six failing at once is unlikely.
- The mindset is "assume breach".

**Follow-up:** How does zero trust relate to this?

**Detail worth adding:** Perimeter security trusts everything inside the network, which is why attackers move sideways so easily once in. Zero trust authenticates and authorizes every request whatever network it comes from, using things like mutual TLS and service identities. It's defence in depth applied to the network itself.

**Revise:** [[cybersecurity/07-security-operations/01-defensive-architecture|Defensive Architecture]], [[cybersecurity/09-cloud-security/02-identity-is-the-perimeter|Identity Is the Perimeter]].

</details>

### Incident response
<!-- q: interview id="a90fa612" level="intermediate" hot="1" -->

Walk me through incident response.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Preparation decides everything else: runbooks, logging that exists *before* you need it, defined roles, practised communication.
- Detection and analysis: is it real, what's the scope, what's the timeline?
- Containment, short-term (isolate the host) then long-term, saving evidence before you clean anything, since memory is gone after a reboot.
- Eradication: remove the foothold and close the way in, assuming the attacker left persistence behind.
- Recovery from known-good backups with close monitoring, then a blameless lessons-learned review with owned actions.

**Follow-up:** Containment and investigation often pull in opposite directions. Who decides?

**Detail worth adding:** Pulling the plug stops the damage but destroys evidence and warns the attacker; watching longer learns more but risks more. That's a business decision about risk tolerance, not a technical one, so the senior move is to lay out the options and escalate it, not decide alone.

**Revise:** [[cybersecurity/07-security-operations/04-incident-response|Incident Response]].

</details>

### Finding an attacker already inside
<!-- q: interview id="19848d3f" level="advanced" hot="1" -->

How would you detect an attacker who is already inside the network?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Look for behaviour, not malware signatures: skilled attackers "live off the land" with PowerShell, `psexec`, WMI and `certutil`.
- Login anomalies: impossible travel, a service account logging in interactively, many failed logins then a success.
- Lateral movement and discovery: one workstation connecting to another, unusual SMB or RDP, scanning or Active Directory enumeration from a laptop.
- Exfiltration: large or unusual outbound transfers, and DNS tunnelling (long, random-looking subdomains), since DNS is usually allowed out.
- Persistence: new scheduled tasks, services or registry run keys.

**Follow-up:** How do you organise detections, and what cheap trick catches intruders with almost no false alarms?

**Detail worth adding:** Map detections to MITRE ATT&CK so you can see coverage gaps systematically instead of piling up ad-hoc rules. And plant honeytokens: a fake credential or file no legitimate person should ever touch, so any use of it is almost certainly an attacker.

**Revise:** [[cybersecurity/07-security-operations/03-threat-intelligence-and-hunting|Threat Intelligence and Hunting]], [[cybersecurity/07-security-operations/02-logging-siem-and-detection|Logging, SIEM and Detection]].

</details>
