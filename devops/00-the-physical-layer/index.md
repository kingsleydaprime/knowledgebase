# The Physical Layer

**The physical layer is the real machines, buildings and cables under "the cloud": servers, the data centres that hold them, and the network that joins them.**

Every abstraction above this (a container, an instance type, an availability zone, a VPC) is a *rental agreement over a physical constraint*. Knowing the constraint tells you where the abstraction leaks. [[devops/08-cloud/01-cloud-fundamentals|Cloud fundamentals]] says "the cloud is someone else's computers"; this section is about those computers. It sits *under* Linux, not after it, and it is short on purpose: it makes four ideas concrete without turning anyone into a facilities engineer.

## What you'll be able to do

By the end of this section you will be able to:

- explain what makes a server different from a laptop, and why IOPS matters more than capacity;
- tell a Type 1 hypervisor from a Type 2, read steal time, and say why a container is not a small VM;
- describe what an availability zone physically is, and what the Uptime tiers promise;
- sketch a leaf-spine data centre network and explain why a VPC is an overlay;
- choose a route into infrastructure work.

## Reading order

1. [[devops/00-the-physical-layer/01-servers-and-what-makes-them-servers|01 — Servers, and What Actually Makes Them Servers]] — the same five components as your laptop, different economics; ECC, IOPS, and **the four problems with one-app-per-server that produced everything else**
2. [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|02 — Virtualisation and Hypervisors]] — Type 1 vs Type 2, oversubscription and steal time, and **why containers are not smaller VMs**
3. [[devops/00-the-physical-layer/03-data-centres|03 — Data Centres]] — power, hot aisle/cold aisle, PUE, the Uptime tiers, and **what an availability zone physically is**
4. [[devops/00-the-physical-layer/04-the-data-centre-network|04 — The Data Centre Network]] — east–west traffic, leaf-spine, oversubscription ratios, VXLAN overlays, and **incast**
5. [[devops/00-the-physical-layer/05-getting-into-infrastructure|05 — Getting Into Infrastructure]] — the roles and what separates them, **hands-on-metal vs infrastructure-as-software**, where certifications actually help, and what to build

## The things worth carrying

1. **A server isn't a different kind of machine — it's the same parts, specified for concurrency and uptime.** ECC is the giveaway → [[devops/00-the-physical-layer/01-servers-and-what-makes-them-servers|01 — Servers, and What Actually Makes Them Servers]]
2. **IOPS, not capacity, is the storage number that decides performance.** Five orders of magnitude between an HDD and an NVMe on random reads → [[devops/00-the-physical-layer/01-servers-and-what-makes-them-servers|01 — Servers, and What Actually Makes Them Servers]]
3. **Underutilisation, not compute scarcity, is what made virtualisation inevitable.** You can't fix a 15%-utilised fleet with faster machines → [[devops/00-the-physical-layer/01-servers-and-what-makes-them-servers|01 — Servers, and What Actually Makes Them Servers]]
4. **CPU and memory virtualisation are nearly free; I/O is where the overhead lives.** So look at disk and network first → [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|02 — Virtualisation and Hypervisors]]
5. **Steal time is your bill for someone else's busy hour.** The visible face of oversubscription → [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|02 — Virtualisation and Hypervisors]]
6. **A VM virtualises hardware; a container virtualises an OS.** Which is why Docker on macOS is running a Linux VM → [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|02 — Virtualisation and Hypervisors]]
7. **Once a running machine is a file, live migration exists** — and hardware maintenance stops being an outage → [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|02 — Virtualisation and Hypervisors]]
8. **Power density, not floor space, is what fills a data centre** → [[devops/00-the-physical-layer/03-data-centres|03 — Data Centres]]
9. **An AZ is the blast radius of a physical event.** Three instances in one AZ share a roof → [[devops/00-the-physical-layer/03-data-centres|03 — Data Centres]]
10. **The facility is almost never your weakest link.** Tier IV is 26 minutes a year; your deploy process is worse → [[devops/00-the-physical-layer/03-data-centres|03 — Data Centres]]
11. **70–80% of data centre traffic is east–west**, which is why the three-tier tree gave way to leaf-spine → [[devops/00-the-physical-layer/04-the-data-centre-network|04 — The Data Centre Network]]
12. **A VPC is an overlay, not a wire.** Nothing physical changed when you chose `10.0.0.0/16` → [[devops/00-the-physical-layer/04-the-data-centre-network|04 — The Data Centre Network]]
13. **SAN gives blocks, NAS gives files, S3 gives neither.** EBS/EFS/S3 in one line → [[devops/00-the-physical-layer/04-the-data-centre-network|04 — The Data Centre Network]]

## Where this connects

| | |
|---|---|
| [[devops/08-cloud/index\|Cloud]] | **The direct consumer.** Instance types, regions, AZs — this is what they're renting |
| [[devops/03-docker/index\|Docker]] | Lesson 02's other half, in depth |
| [[networking/index\|Networking]] | Lesson 04 turns that subject's assumptions around for a data centre |
| [[os/13-isolation-and-containers\|OS: isolation]] | The kernel primitives under containers |
| [[architecture/01-system-design-fundamentals/03-availability-and-reliability\|availability]] | Where the tier numbers turn into design |
| [[hardware/index\|Hardware]] | The layer below this one — boards, not buildings |

## Try it yourself

1. **Run a Type 2 hypervisor properly.** Build a three-VM lab, deliberately oversubscribe it, and watch `%st` appear in `top` under load, and you will see lesson 02 happen.
2. **Measure the thing you rent.** `fio` against an EBS volume vs an instance-store NVMe vs a local disk. The IOPS table in lesson 01 is only real once you've reproduced it
3. **Take one workload and place it badly on purpose** — same-AZ vs cross-AZ vs cross-region — and record the latency difference. That's lesson 03's single-digit-millisecond claim, verified
4. **Trace a packet out of a container** and count the encapsulation. `tcpdump` on the underlay while pinging across a VPC makes lesson 04's overlay point undeniable
5. **Ask for a tour.** Most colocation providers will show a prospective customer a hall. Twenty minutes in a cold aisle beats any amount of reading

## Related
- [[devops/index|DevOps]] — the whole subject
- [[devops/08-cloud/index|Cloud]] — where all of this gets rented instead

## About this section

- **Level:** beginner to intermediate; only The Data Centre Network is intermediate.
- **Sources:** written from reading and cross-checking published material; none of it comes from racking a server or working in a data centre hall.
- **Checked:** nothing here has been measured first-hand yet; the five steps in Try it yourself are how to check it.
- **Not covered yet:** liquid and immersion cooling in any depth, power distribution below the rack PDU, Fibre Channel specifics, RDMA/RoCE beyond a mention, GPU-cluster fabrics (NVLink, InfiniBand), which the GPU and Parallel Computing subject would need, and the economics of buying capacity.
