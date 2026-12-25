---
id: 8f285dfd-afa6-49f0-bd36-e3e0c8f39957
---

# Kubernetes and Terraform 1: Servers from Files

**Infrastructure as code is describing servers, networks, firewalls and DNS in files, which a tool (Terraform) turns into a plan — exactly what will change — and then applies.**

## Before you start
<!-- bite: bda6bfef-32cc-4e9b-9be9-54e01aa6218e -->

You should have the deployed system from [[backend/frameworks/flask/08-production/094-ci-and-deployment-2|CI and Deployment 2]], DNS/TLS from [[backend/frameworks/flask/08-production/093-dns-and-tls|DNS and TLS]], and Docker images from [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2]].

After this lesson you will be able to:

1. Describe infrastructure (network, firewalls, servers, load balancer, DNS) as Terraform files with remote locked state.
2. Build a three-node k3s cluster (etcd quorum) plus data servers, with delete protection on everything that holds data.
3. Change infrastructure through pull requests: plan reviewed, apply from an approved saved plan, drift detected nightly.

## What infrastructure as code is
<!-- bite: 6060ec5c-adbd-4461-84a3-71e23813d1a5 -->

One VPS runs everything, and its setup lives in a wiki page with screenshots. So how do the servers, network, firewall, load balancer and DNS become files — reviewable, plannable, rebuildable — before Kubernetes even enters? **The files are reviewed like code; the plan is read before every apply; the state file remembers what exists.** Clicking in a provider's website builds a snowflake nobody can rebuild. Files build the same thing every time.

This is part 1 of 2. Here: Terraform for network, servers, load balancer and DNS, with a three-node k3s cluster. Part 2 runs Mama Put on that cluster: Deployments, the headless Service the gateway already understands, cert-manager, rolling updates, PodDisruptionBudgets, autoscaling bounded by the connection budget, and CI deploys with kubectl.

One honesty line, as in CI and Deployment 1: **none of this was run while writing.** Neither Terraform nor kubectl nor a local cluster tool is installed on the machine this lesson was written on (checked), so every command below is taught for your first real run — queued live, see About this lesson — never claimed as executed here.

## Where we stopped
<!-- bite: fb7ec8fc-4f2c-4375-85e5-b8dece819e98 -->

Production Config and Docker 3's Compose file runs the whole system on one server, and CI and Deployment 2's production override adds Caddy and two gateways on it. That server was created by hand, its firewall rules live in a provider screenshot, its DNS is typed into a registrar form, and "rebuild it on a bigger box" means re-doing all of it from memory. One server is also one failure: the disk, the host, the provider region.

## Think of it like this
<!-- bite: 6e4e9195-a368-4dde-8971-e0150591f1ad -->

The difference between a market stall assembled each morning from memory and one built from a written plan with numbered crates: the plan survives the builder. Anyone can rebuild stall seven from its crate list and the seating chart, and a change (move the stall, add a crate) shows up as a diff a second person can read before anything moves.

**Where the picture stops working.** Crates don't have state that forgets. Terraform's state file *is* its memory of what exists — lose it and Terraform believes nothing exists while the servers sit there billing you. That's why the state gets a locked bucket, versioning, and the same care as the ledger.

## Terms used in this lesson
<!-- bite: 1949c65f-2474-4798-8890-0b62b78644ce -->

1. **Infrastructure as code (IaC)**: This is describing infrastructure in files, applied by a tool, instead of clicking in a console.
2. **State**: This is Terraform's record of what it created — resource IDs and attributes, including secrets passed to servers. It lives in a private, locked bucket, never in git.
3. **Plan**: This is Terraform's preview: `+` create, `~` change, `-` destroy, `-/+` replace. Read every time; apply the saved plan, never a fresh guess.
4. **k3s**: This is a lightweight Kubernetes distribution fitting one binary; three server nodes run its built-in etcd quorum.
5. **Drift**: This is reality diverging from the files — someone clicked something. A nightly plan with `-detailed-exitcode` (2 = drift) reports it.

## Step 1: the files and the providers
<!-- bite: 512ff9a3-5ca2-4e3a-ad2f-ab2b81b946c8 -->

A new folder, `infra/`, beside the services:

```hcl
# infra/versions.tf
terraform {
  required_version = ">= 1.10"
  required_providers {
    hcloud     = { source = "hetznercloud/hcloud", version = "~> 1.50" }
    cloudflare = { source = "cloudflare/cloudflare", version = "~> 5.0" }
  }
}

provider "hcloud" {}        # reads HCLOUD_TOKEN from the environment
provider "cloudflare" {}    # reads CLOUDFLARE_API_TOKEN
```

The lesson uses Hetzner Cloud, which is cheap and simple, and Cloudflare for DNS. Their nearest data centres are in Europe, around 100 ms from Lagos; a provider with a region closer to your customers uses the same ideas with its own resource names. The tokens come from the environment, never from the files: an `hcloud` token can delete every server you have.

`infra/variables.tf` holds what changes between setups: the location, the server types, your own address for SSH, the domain's zone id, and `k3s_token`, marked `sensitive = true` so Terraform never prints it.

## Step 2: where the state lives
<!-- bite: 2227d5d6-0738-4898-a234-a88c187f79d4 -->

State is the most important file you never edit. It holds every resource's id, and **secrets** too: anything passed to a server, like the k3s token in its first-boot script. So it can't live in git, and it can't live only on your laptop.

```hcl
# infra/backend.tf
terraform {
  backend "s3" {
    bucket                      = "mama-put-tfstate"
    key                         = "prod/terraform.tfstate"
    region                      = "auto"
    endpoints                   = { s3 = "https://<account id>.r2.cloudflarestorage.com" }
    use_lockfile                = true
    skip_credentials_validation = true
    skip_region_validation      = true
    skip_requesting_account_id  = true
    skip_metadata_api_check     = true
    skip_s3_checksum            = true
    use_path_style              = true
  }
}
```

1. **A private bucket** in S3-compatible storage (here Cloudflare R2; the `skip_` lines are what a non-AWS store needs). Only you and the CI job can read it.
2. **`use_lockfile = true`**: while one `apply` runs, it holds a lock file in the bucket, so a second person or job can't change the same servers at the same time and corrupt the state.
3. **Versioning on the bucket**, switched on once in R2's settings, so a damaged state can be rolled back to yesterday's.

## Step 3: network and firewalls
<!-- bite: cde7bc34-95c1-4018-84a0-65ca4188d8af -->

```hcl
# infra/network.tf
resource "hcloud_network" "private" {
  name     = "mama-put"
  ip_range = "10.0.0.0/16"
}

resource "hcloud_network_subnet" "servers" {
  network_id   = hcloud_network.private.id
  type         = "cloud"
  network_zone = "eu-central"
  ip_range     = "10.0.1.0/24"
}

resource "hcloud_firewall" "nodes" {
  name = "mama-put-nodes"
  rule {
    direction  = "in"
    protocol   = "tcp"
    port       = "22"
    source_ips = [var.admin_cidr]
  }
  rule {
    direction  = "in"
    protocol   = "tcp"
    port       = "6443"                    # the Kubernetes API, for kubectl
    source_ips = [var.admin_cidr]
  }
}
```

The nodes' public side lets in only SSH and the Kubernetes API, and only from your address. Ports 80 and 443 aren't open to the internet at all: customers reach the **load balancer**, which reaches the nodes over the private network, which this firewall doesn't filter. The data servers' firewall, `hcloud_firewall.data`, is the same with only port 22. Postgres and Redis are reachable only at their private addresses, `10.0.1.20` and `10.0.1.21`.

Notice the references: `hcloud_network.private.id` isn't written down anywhere. Terraform learns it when the network is created, and creates things in the right order because of these references.

## Step 4: the servers
<!-- bite: 413b0bbf-5bcc-43c7-8498-218e90b2a52b -->

```hcl
# infra/servers.tf
resource "hcloud_server" "node" {
  count              = 3
  name               = "mama-put-node-${count.index + 1}"
  server_type        = var.node_type
  image              = "ubuntu-24.04"
  location           = var.location
  ssh_keys           = [hcloud_ssh_key.me.id]
  firewall_ids       = [hcloud_firewall.nodes.id]
  delete_protection  = true
  rebuild_protection = true
  labels             = { role = "node" }

  network {
    network_id = hcloud_network.private.id
    ip         = "10.0.1.${10 + count.index}"            # 10.0.1.10, .11, .12
  }

  user_data = templatefile("${path.module}/cloud-init/k3s.yaml", {
    first    = count.index == 0
    node_ip  = "10.0.1.${10 + count.index}"
    token    = var.k3s_token
  })

  depends_on = [hcloud_network_subnet.servers]
}
```

1. **`count = 3`**: one block, three servers, numbered by `count.index`. A fourth node is one character (and exactly one more resource — 17 becomes 18, asserted in the diagram script).
2. **`delete_protection`** means a mistaken `terraform destroy`, or a click in the website, can't delete them without first turning protection off, on purpose. The data servers also get `lifecycle { prevent_destroy = true }`, so even a plan that would replace them fails.
3. **`labels = { role = "node" }`**: the load balancer finds its targets by this label (Step 5), so a fourth node joins it with no other change.

`cloud-init/k3s.yaml` installs k3s on first boot. The first node starts the cluster; the other two join it, all three as **servers**, so the cluster survives losing any one of them:

```yaml
#cloud-config
runcmd:
  - >
    curl -sfL https://get.k3s.io | K3S_TOKEN='${token}' INSTALL_K3S_EXEC='server
    %{ if first }--cluster-init%{ else }--server https://10.0.1.10:6443%{ endif }
    --node-ip ${node_ip} --flannel-backend wireguard-native --disable servicelb' sh -
```

1. **`--cluster-init` on the first, `--server` on the others**: k3s's built-in etcd, copied across the three. Two out of three can keep the cluster going.
2. **`--flannel-backend wireguard-native`**: traffic between pods on different nodes is encrypted. The DNS and TLS lesson left this open: inside one server, plain HTTP never left the machine; between servers it would cross a network, so now it's wrapped.
3. **`--disable servicelb`**: the Hetzner load balancer does that job.

The data servers' `cloud-init/data.yaml` installs Docker and starts `compose.data.yaml`: the Postgres primary and replica services from the Compose file (with [[backend/frameworks/flask/08-production/090-read-replicas-and-partitioning-1|lesson 090]]'s replica), both Redis servers, and MinIO (Scaling Out 2's photo store), with the primary on `10.0.1.20` and the replica on `10.0.1.21`.

## Seeing the whole estate
<!-- bite: 68a1b572-3b31-4eeb-ab7e-e0304ccb3498 -->

What those files describe, counted.

![What the Terraform files describe: an SSH key, one private network with its subnet, two firewalls admitting SSH and the Kubernetes API from your address only, five servers with three cluster nodes and two data servers, a load balancer on the private network sending ports 80 and 443 to the nodes, and DNS A and AAAA records for api: 17 resources in all, with the state in a locked bucket.](../../../images/fl11b-tf-estate.svg)

## Step 5: the load balancer and DNS
<!-- bite: 2878aaca-59ba-4199-9a4c-79cc89c22401 -->

```hcl
# infra/lb.tf
resource "hcloud_load_balancer" "web" {
  name               = "mama-put-web"
  load_balancer_type = "lb11"
  location           = var.location
}

resource "hcloud_load_balancer_network" "web" {
  load_balancer_id = hcloud_load_balancer.web.id
  network_id       = hcloud_network.private.id
}

resource "hcloud_load_balancer_target" "nodes" {
  load_balancer_id = hcloud_load_balancer.web.id
  type             = "label_selector"
  label_selector   = "role=node"
  use_private_ip   = true
  depends_on       = [hcloud_load_balancer_network.web]
}

resource "hcloud_load_balancer_service" "https" {
  load_balancer_id = hcloud_load_balancer.web.id
  protocol         = "tcp"
  listen_port      = 443
  destination_port = 443
  proxyprotocol    = true
}
# ... and the same for port 80

# infra/dns.tf
resource "cloudflare_dns_record" "api_a" {
  zone_id = var.zone_id
  name    = "api"
  type    = "A"
  content = hcloud_load_balancer.web.ipv4
  ttl     = 300
  proxied = false
}
# ... and AAAA with hcloud_load_balancer.web.ipv6
```

The load balancer only passes TCP through, so TLS still ends inside the cluster, where cert-manager gets the certificate (part 2). **`proxyprotocol = true`** sends the customer's real address along with each connection. Without it, every request would seem to come from the load balancer, and Security 1's rate limits would treat all of Lagos as one customer. (In this stack the hop count is unchanged in kind from DNS and TLS: Traefik is the one proxy in front of the gateways, so `BEHIND_PROXY_HOPS` stays 1 for the gateway and 2 for the API — the LB is transport, not an HTTP hop.)

The DNS records point at the load balancer, with a 300-second TTL: the DNS and TLS lesson's server move, written as code. The old VPS keeps serving until its log goes quiet.

## Step 6: plan, review, apply
<!-- bite: 073c41aa-9f99-4211-9501-3e07d9be0ae2 -->

When you run this for the first time (queued live — recall the honesty line at the top):

```bash
cd infra
terraform init                 # downloads the providers, connects to the state bucket
terraform plan -out tfplan     # Plan: 17 to add, 0 to change, 0 to destroy.
terraform apply tfplan         # does exactly what that plan said, nothing else
terraform output               # the load balancer's addresses, the nodes' addresses
```

**Read the plan every time.** It marks each resource `+` (create), `~` (change in place), `-` (destroy), or `-/+` (destroy and create again). That last one, on a server, means the server and everything on its disk is replaced. Changing a server's `image` or its `user_data` does that. On a node it's survivable; on a data server, `prevent_destroy` stops it.

## Step 7: changes through pull requests
<!-- bite: a6c080ae-ae9d-4c10-9c06-e63dc2b7c8e9 -->

Nobody runs `apply` from a laptop once this works. `.github/workflows/infra.yml`:

1. **On a pull request** touching `infra/`: `terraform fmt -check`, `terraform validate`, `terraform plan`, and the plan posted as a comment. Reviewers read what will happen, not only the file changes.
2. **On merge to main**: one job makes the plan and saves it; a second job, in a GitHub environment that needs your approval (like CI and Deployment 2's deploy), applies **that saved plan**. If anything changed between the plan you approved and the apply, Terraform refuses.
3. **Every night**: `terraform plan -detailed-exitcode`. Exit code 0 means nothing to change, 2 means the real world doesn't match the files. Someone clicked something. The job opens an issue, and the fix is a pull request either way: put the change in the files, or apply to undo it.

The CI job's cloud tokens are scoped as tightly as the providers allow, and the state bucket's key can read and write only that bucket.

## The Python in this lesson
<!-- bite: 1fdfb839-d117-43f1-b20d-b787a0b82188 -->

No Python this lesson either — Terraform is its own language (HCL), and the honest note is the same as CI's: the *files* are the code, reviewed like code. Two touchpoints with this codebase:

1. **State contains secrets**: the k3s token and anything passed via `user_data` live in state, which is why the bucket is private, locked, and versioned — the same confidentiality rule as the ledger's grants, applied to infrastructure.
2. **References are the dependency graph**: `hcloud_network.private.id` threading through resources is how creation order is expressed; renaming a resource in files without updating references breaks plans loudly, which is the point.

## Your project so far
<!-- bite: 5afd9672-9b19-4b62-adc8-b262cd4d3e7f -->

```text
mama-put/
├── infra/
│   ├── versions.tf · variables.tf · backend.tf
│   ├── network.tf        ← private network + subnet + two firewalls
│   ├── servers.tf        ← 3 k3s nodes + 2 data servers (delete protection)
│   ├── lb.tf · dns.tf    ← load balancer (PROXY protocol) + A/AAAA at TTL 300
│   └── cloud-init/       ← k3s.yaml (cluster-init etcd), data.yaml (Compose data stack)
└── .github/workflows/infra.yml   ← plan on PR, approved saved-plan apply, nightly drift check
```

Only the new files are shown. Nothing runs on the cluster yet — that's part 2.

## Common mistakes
<!-- bite: b36693a9-5800-4615-8c6b-c99ad7ae8cae -->

1. **State in git or on a laptop.** State holds secrets and the only map of what exists. Private locked bucket, versioning on, CI-scoped keys.
2. **Applying an unreviewed plan.** Read the `+`/`~`/`-`/`-/+` marks every time; `-/+` on a data server is a disk replacement wearing a costume.
3. **No delete protection.** One mistaken destroy (or click) ends the database. `delete_protection` + `prevent_destroy` on data servers.
4. **Floating provider versions.** `~>` ranges are a floor, not a pin; review provider upgrades like dependency upgrades.
5. **Hand-clicked drift.** Anything changed in a console shows up in the nightly plan as exit 2. Fix by PR either way — files or undo — never by accumulating clicks.

## Check your understanding
<!-- bite: 94188e93-bee7-404f-9bbd-6de474ff9a72 -->

Try each one before you open the answer.

1. <!-- q: exact id="422893ac" answer="17" -->
   The Terraform files describe how many resources in total on first apply?

   <details><summary>Answer</summary>

   17 (asserted in the diagram script by summing the resource counts): ssh key 1, network + subnet 2, firewalls 2, servers 5 (3 nodes + 2 data), load balancer 5 (itself, network attachment, target, 2 services), DNS records 2. A fourth node makes it 18 — exactly +1.

   </details>

2. <!-- q: open id="6a38d446" -->
   Why does the state live in a locked, versioned bucket instead of a file in the repo?

   <details><summary>Answer</summary>

   State holds every resource id *and* secrets passed to servers (the k3s token). In git it would leak and collide between operators; on one laptop it would be lost with the laptop; unlocked, two applies corrupt it. Bucket + lockfile + versioning is the durable, exclusive, recoverable answer.

   </details>

3. <!-- q: mcq id="1c5ea863" -->
   A plan shows a data server as `-/+`. What does that mean and why does it fail to apply?

   - [x] Destroy-and-recreate: Terraform will replace the whole server and its disk — and `prevent_destroy` refuses it outright
   - [ ] In-place update, safe to approve
   - [ ] A new server added alongside
   - [ ] Cosmetic label change

   <details><summary>Answer</summary>

   `-/+` replaces the resource: disk and all. On a data server that's data loss, which is why `prevent_destroy` exists — the plan errors instead of offering the button.

   </details>

4. <!-- q: open id="399586fa" -->
   Why `proxyprotocol = true` on the load balancer, in this stack's terms?

   <details><summary>Answer</summary>

   Without PROXY protocol every connection appears to come from the load balancer, so Security 1's per-IP rate limits would count all of Lagos as one customer. With it, Traefik receives the real client address via `X-Forwarded-For` and the hop counts stay gateway 1 / API 2 (`BEHIND_PROXY_HOPS`) exactly as in DNS and TLS.

   </details>

5. <!-- q: gap id="fc843aee" answers="drift" -->
   The nightly `terraform plan -detailed-exitcode` exits 2 when reality and files disagree — that divergence is called ___.

   <details><summary>Answer</summary>

   **Drift**. Someone changed something by hand; the fix is a pull request either way — put the change in the files, or apply to undo it.

   </details>

## Practice
<!-- bite: 45501aeb-6e65-41c5-bf94-937f3c52c23e -->

1. Write `infra/` as above, `init`, and read the first plan end to end before applying anything.
2. Apply to the three-node cluster, run the nightly drift check, then make one console click (change a firewall rule in the website) and watch the drift job report it.

**Done when** the plan reads "17 to add" and apply produces three reachable k3s nodes plus the data servers; a deliberate console change is caught by the nightly drift plan; a second `apply` of the saved plan is refused if the world moved since approval; and `terraform destroy` without removing protections refuses on the data servers.

## Before moving on
<!-- bite: deae3b3a-63cd-4363-ac65-f83cf6f0a841 -->

Servers, network, firewall, load balancer and DNS are now files with a plan you read before every change — seventeen resources, state locked in a bucket, drift caught nightly.

Next, Mama Put itself moves onto the cluster: Deployments spread by topology, the headless Service the gateway already understands, cert-manager for TLS, rolling updates with a polite preStop, and CI deploying with kubectl.

**Next:** [[backend/frameworks/flask/08-production/097-kubernetes-and-terraform-2|Kubernetes and Terraform 2: Mama Put on Kubernetes]]. Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl.

## Related
<!-- bite: 1aa482f2-da96-4b0f-a0d3-3bd87b4f0e3a -->

- [[backend/frameworks/flask/08-production/094-ci-and-deployment-2|Previous: CI and Deployment 2]]
- [[backend/frameworks/flask/08-production/093-dns-and-tls|DNS and TLS]] — the records and TTL discipline infra now owns
- [[backend/12-microservices/08-api-gateways/index|API Gateways]] — the gateway concept Kubernetes re-homes in part 2

## About this lesson
<!-- bite: d90c0228-6175-4bcd-904b-2fe93d5b53ea -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform 1]] in Terraform/HCL idiom, and not run — checked at authoring: `terraform`, `kubectl`, `kind` and `k3s` are all absent from this machine, so no plan, apply, or cluster was executed here and the lesson says so; the first run is queued live. Adaptations pinned: the estate is 17 asserted resources (ssh key, network+subnet, two firewalls, five servers — three k3s nodes with etcd `--cluster-init`/`--server` quorum and wireguard flannel transport, two data servers under `prevent_destroy` running the Compose data stack including [[backend/frameworks/flask/08-production/090-read-replicas-and-partitioning-1|lesson 090]]'s replica and Scaling Out 2's MinIO — load balancer with PROXY protocol, A/AAAA DNS at TTL 300), with state in a locked, versioned S3/R2 bucket (`use_lockfile`, sensitive variables never printed); change flow is PR-plan → approved saved-plan apply → nightly drift detection, mirroring CI and Deployment's environment gating. Manifests here are text only: no Python executes in this lesson, and the Python touchpoints (state secrecy, reference graph) are named as such. Live risks queued: every command in Steps 6–7 against the installed Terraform/provider/k3s versions, provider resource schemas against the pinned ranges, backend `skip_*` options for R2, k3s installer flags, and LB target/health behaviour against the headless service of part 2.
- **Level:** Advanced. Part 1 of 2 on Kubernetes and Terraform, in [[backend/frameworks/flask/index|Flask]]. Covers infrastructure as code (providers, locked remote state, network and firewalls, protected servers, load balancer with PROXY protocol, DNS records), the three-node k3s cluster shape, plan-review-apply discipline, and pull-request-driven infrastructure change with nightly drift detection.
