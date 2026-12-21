---
id: 9c86173a-596a-4bbc-a9a2-8dd5a8d1c36a
kind: interview-bank
---

# DevOps Interview Questions: Linux, Containers and Operations

These questions check whether you can keep a real system running: find what's eating a server, build a container that's small and safe, ship code through a pipeline, and handle an outage calmly. Interviewers listen for a method, not a list of commands.

## Linux

### A server at 100% CPU
<!-- q: interview id="fc25cca1" level="intermediate" hot="2" -->

A server is at 100% CPU. Walk me through what you do.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Open `top` or `htop`: is it one process or many? Compare the load average with the number of cores; load 8 on 8 cores is busy but fine, load 80 is a queue.
- Split the CPU time into user (`us`), system (`sy`) and iowait (`wa`): high user is the app computing, high system is too many system calls or context switches, and high iowait means it isn't CPU-bound at all but waiting on disk.
- Find the thread with `top -H` or `pidstat -t`; in a JVM, match the thread ID to a thread dump.
- Profile instead of guessing: `perf top`, or a flame graph.
- Ask whether the CPU is only a symptom: a garbage-collection spiral, a retry storm or many threads fighting over one lock all show up as 100% CPU.

**Follow-up:** `wa` is at 60% and `us` is low. What does that tell you, and where do you look next?

**Detail worth adding:** The CPU is mostly idle, waiting on disk, so the problem is I/O, not compute. Look with `iostat -x` for a disk at full utilisation and `iotop` for the process doing the reads or writes: often a missing database index, a log flood, or swapping because memory ran out. Spotting this split early is the fastest branch in the whole investigation.

**Revise:** [[devops/01-linux/index|Linux]], [[devops/07-observability/index|Observability]].

</details>

### A full disk
<!-- q: interview id="a453a842" level="intermediate" hot="2" -->

The disk is full. Find the cause and fix it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `df -h` shows which filesystem is full.
- `du -sh /* 2>/dev/null | sort -rh | head`, then walk down into the biggest folder (often `/var/log`).
- If `df` says full but `du` can't find the space, a deleted file is still held open by a process: its space isn't freed until the last handle closes.
- `lsof +L1` lists open files with zero links, the usual culprit being a log that rotation deleted while the app kept writing to it.
- Fix it by restarting that process, or by truncating the file through `/proc/<pid>/fd/<n>`.

**Follow-up:** The error says "No space left on device", but `df -h` shows 40% free. What's going on?

**Detail worth adding:** You've run out of inodes, not bytes. Every file needs one, so millions of tiny files (a cache folder, a mail queue, session files) can use them all up while space remains. `df -i` shows it; delete or archive the tiny files and fix whatever keeps creating them.

**Revise:** [[devops/01-linux/index|Linux]].

</details>

### File permissions and chmod 777
<!-- q: interview id="d739e2e7" level="intermediate" hot="1" -->

Explain Linux file permissions, and what `chmod 777` really does.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Three sets, for the owner, the group and everyone else, each with read (4), write (2) and execute (1).
- On a directory the meanings change: `r` lists its contents, `w` creates or deletes entries inside it, and `x` lets you enter it.
- You can have `x` without `r`: you can enter a directory and open a file whose name you know, but not list it.
- `chmod 777` lets everyone read, write and execute; it isn't a fix but giving up, and it's often the actual vulnerability.
- When someone reaches for it, the real problem is usually the file's owner or a missing `x` on a parent directory.

**Follow-up:** What do the setuid and sticky bits do?

**Detail worth adding:** Setuid makes a program run as its owner rather than the caller; that's how `passwd` can edit a root-owned file, and it's why setuid binaries are a classic privilege-escalation target. The sticky bit on a directory such as `/tmp` lets anyone create files but only the owner delete them, otherwise any user could delete everyone else's temp files.

**Revise:** [[devops/01-linux/index|Linux]].

</details>

### Processes, threads and zombies
<!-- q: interview id="a19369f0" level="intermediate" hot="1" -->

What's the difference between a process and a thread, and what is a zombie process?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A process has its own address space; threads share their process's address space.
- On Linux both are tasks to the scheduler, and the flags passed to `clone()` decide what's shared.
- A zombie is a process that has exited but whose parent hasn't called `wait()` to collect its exit status.
- A zombie holds no memory, only a slot in the process table.
- Many zombies point to a bug in the parent, not the child.

**Follow-up:** Why does this matter when your app runs as PID 1 inside a container?

**Detail worth adding:** PID 1 must reap orphaned children and gets no default signal handlers. An app that doesn't reap piles up zombies, and one that ignores `SIGTERM` is `SIGKILL`ed after the grace period and drops in-flight requests. That's what `docker run --init` (tini) is for: a tiny init that reaps and forwards signals.

**Revise:** [[devops/01-linux/index|Linux]], [[os/02-processes-and-threads|Processes and Threads]].

</details>

## Containers and Kubernetes

### What a container really is
<!-- q: interview id="a5d187ba" level="intermediate" hot="2" -->

What is a container, really? How is it different from a virtual machine?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A container is an ordinary process on the host's kernel with a restricted view; the kernel has no "container" object.
- Namespaces limit what it can *see*: its own process IDs, network, mounts, hostname and users.
- Cgroups limit what it can *use*: CPU, memory and I/O.
- A layered filesystem (overlayfs) stacks read-only image layers under a thin writable one, which is why images cache and ship cheaply.
- A VM virtualises hardware and runs its own kernel: stronger isolation, but seconds to start and gigabytes of overhead, against a container's milliseconds and megabytes.

**Follow-up:** What does sharing the host kernel mean for security?

**Detail worth adding:** A kernel exploit escapes a container but usually not a VM. That's why platforms that run strangers' code use lightweight VMs or sandboxes (Firecracker, gVisor) rather than plain containers, and why `--privileged` or mounting the Docker socket into a container is effectively giving it root on the host.

**Revise:** [[devops/03-docker/index|Docker]].

</details>

### A small, safe Docker image
<!-- q: interview id="0599a8fb" level="intermediate" hot="2" -->

How do you make a Docker image small and secure?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A multi-stage build: compile in a full image, copy only the result into a small runtime image, often 1 GB down to 100 MB.
- Order layers by how often they change: copy the dependency files and install *before* copying the source, so a code change doesn't rebuild the dependencies.
- A `.dockerignore` that keeps `.git`, `node_modules` and secrets out of the build context.
- Run as a non-root `USER`, and pin the base image version instead of `:latest`.
- A minimal base (distroless or Alpine; Alpine's musl has caused real DNS and compatibility surprises), and scan images in CI with Trivy or Grype.

**Follow-up:** You add a secret in one layer and delete it in the next. Is it gone?

**Detail worth adding:** No. Layers can't be changed, so the file is still inside the earlier layer, and anyone with the image can pull it out with `docker history` or by unpacking the layers. Secrets never go in an image: use build secrets for the build and inject them at runtime.

**Revise:** [[devops/03-docker/index|Docker]], [[devops/06-secret-management/index|Secret Management]].

</details>

### What happens on kubectl apply
<!-- q: interview id="bcdc8691" level="intermediate" hot="1" -->

What actually happens when you run `kubectl apply`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The manifest goes to the API server, which checks who you are, what you may do, runs admission controllers and validates it, then saves it to etcd; at that point your request is done.
- The Deployment controller sees a Deployment with no ReplicaSet and creates one; the ReplicaSet controller sees 0 of 3 pods and creates Pod objects.
- The scheduler sees pods with no node, filters the nodes that fit, scores them and binds each pod to one.
- The kubelet on that node sees a pod bound to it, pulls the images and asks the container runtime to start it.
- Everything after the save is asynchronous: each controller works on its own.

**Follow-up:** Why doesn't a controller crashing in the middle of this break anything?

**Detail worth adding:** Because every controller runs a reconciliation loop: it compares the desired state with the actual state and takes one step to close the gap. It's level-triggered, not edge-triggered, so a missed event doesn't matter; after a restart the next loop sees the same gap and carries on.

**Revise:** [[devops/10-orchestration/index|Orchestration]].

</details>

## Delivery and operations

### A good CI/CD pipeline
<!-- q: interview id="8d99c84b" level="intermediate" hot="2" -->

What makes a good CI/CD pipeline?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fast feedback: PR checks under about 10 minutes, cheap checks first (lint, type-check), expensive ones later, in parallel.
- Build once and promote the same artifact, so the binary you tested in staging is the one that reaches production.
- Config comes from the environment and secrets from a secret manager, never baked into the image; pin dependencies and base images so builds are reproducible.
- Rollback is a tested, first-class path, not "we'll roll forward" at 3 a.m.
- The pipeline is the only way to production; manual deploys make its guarantees optional.

**Follow-up:** Compare rolling, blue-green and canary deploys, and say where feature flags fit.

**Detail worth adding:** Rolling replaces instances a few at a time (the default). Blue-green runs a full second copy and switches traffic at once, so rollback is instant but you pay double. Canary sends a small slice of traffic to the new version first and needs good metrics to judge it. Feature flags separate *deploying* code from *releasing* it, so you can ship it switched off and turn it on later, which is the most useful idea of the four.

**Revise:** [[devops/05-ci-cd/index|CI/CD]], [[devops/05-ci-cd/10-deployment-strategies-1/index|Deployment Strategies 1–3]], [[devops/11-delivery-and-advanced/index|Delivery and Advanced]].

</details>

### Logs, metrics and traces
<!-- q: interview id="829362df" level="intermediate" hot="2" -->

Logs, metrics and traces: what is each one for?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Metrics are numbers aggregated over time: cheap, good for dashboards and alerts, and they answer "is something wrong?"
- Logs are individual events with detail: costly at volume, good for forensics, and they answer "what exactly happened to this request?"
- Traces follow one request across services with the time at each hop, and answer "where did the time go?"
- The rule: alert on metrics, debug with traces, confirm with logs.
- Alert on symptoms users feel, such as error rate or latency, not causes like high CPU.

**Follow-up:** Someone adds the user ID as a Prometheus label. What happens?

**Detail worth adding:** Every distinct label value creates a separate time series, so a label with a million users makes a million series, and memory use climbs until Prometheus falls over. High-cardinality values like user or request IDs belong in logs and traces. Structured JSON logs that carry the trace ID are what let you jump from a trace to its logs.

**Revise:** [[devops/07-observability/index|Observability]].

</details>

### The first five minutes of an outage
<!-- q: interview id="deef8d8a" level="intermediate" hot="2" -->

Production is down. What do you do in the first five minutes?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Mitigate before diagnosing: roll back the last deploy, fail over or shed load, because restoring service comes first and understanding it comes after.
- Communicate: post in the incident channel what you know and what you're doing.
- Check what changed: deploys, config, feature flags, an expiring certificate, a dependency's status page, since most incidents follow a change.
- Look at the golden signals: latency, traffic, errors and saturation.
- Save the evidence (a thread dump, heap dump, logs) before restarting, because a restart fixes the symptom and destroys the diagnosis.

**Follow-up:** What makes a good postmortem afterwards?

**Detail worth adding:** It's blameless, it digs to a real root cause by asking "why" more than once, and every action item has an owner. The goal is to find the gap in the system that let one human mistake become an outage, not who typed the command. Blaming people teaches them to hide incidents, which is worse than the incident itself.

**Revise:** [[devops/12-sre-and-platform-engineering/index|SRE and Platform Engineering]].

</details>
