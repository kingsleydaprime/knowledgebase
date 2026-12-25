---
id: 6e556c8c-29d6-4a27-acfb-4aac60c5345a
---

# Kubernetes and Terraform 1: Servers from Files

**Infrastructure as code means writing down the servers, networks, firewalls and DNS records you want in files, and letting a tool make the real ones match.**

## Before you start
<!-- bite: 9659d16c-3f7e-4ac5-811d-784ec35354ae -->

You should have the deploy from [[backend/frameworks/axum/08-production/101-ci-and-deployment-2|CI and Deployment 2]], the safe-change rules from [[backend/frameworks/axum/08-production/102-ci-and-deployment-3|CI and Deployment 3]], the DNS records from [[backend/frameworks/axum/08-production/100-dns-and-tls|DNS and TLS]], and the replica from [[backend/frameworks/axum/08-production/097-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1]]. A cloud account helps; every step can be read first.

The ideas are taught in the core's [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|Infrastructure as Code]] and, in depth, in DevOps's [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning & Terraform]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Describe Mama Put's servers, network, firewalls, load balancer and DNS in Terraform files.
2. Keep Terraform's state safe: private, locked, and never in git.
3. Start a three-node Kubernetes cluster (k3s) on the servers as they're created.
4. Change infrastructure through pull requests, with a reviewed plan and a nightly drift check.

## What infrastructure as code is
<!-- bite: e1796c61-285e-4240-87af-dc3cc9a9d0c9 -->

Mama Put runs on one server. Three API copies, two gateways and a replica all sit on the same machine, so the day its disk dies, they all die together. The fix is several servers. But who makes them, sets up their firewalls and networks, points DNS at them, and remembers exactly how, so it can be done again at 3 a.m. after a disaster? Clicking through a provider's website once is easy. Clicking through it the same way twice is not. **The files live in git, are reviewed like code, and can build the same setup again from nothing.**

Terraform (and OpenTofu, its open-source fork, which reads the same files) works in three moves: you **write** what you want, `terraform plan` **shows** what it would change to get there, and `terraform apply` **does** it. It remembers which real resource belongs to which block in a **state** file, so the next plan only shows the difference.

## Where we stopped
<!-- bite: 6c2fc8cd-597f-497a-8e6a-8036b4eba0c7 -->

One VPS, made by hand, running everything with Compose. After this part:

![What the Terraform files describe: an SSH key, one private network, two firewalls (SSH and the Kubernetes API from your address only), five servers (three cluster nodes, two data servers), a load balancer on the private network sending ports 80 and 443 to the nodes, and DNS A and AAAA records for api: 17 resources, with the state in a locked bucket](../../../images/ax-tf-plan.svg)

Three **cluster nodes** run the stateless parts (gateways, API copies, worker, notifications) under Kubernetes, in part 2. Two **data servers** run what holds state: Postgres and its replica, both Redis servers and MinIO, with Compose, as they do now. Keeping databases out of Kubernetes is a choice many teams make: Kubernetes is great at replacing things, and databases are the things you least want replaced.

## Think of it like this
<!-- bite: c7b5141b-2f0d-457b-a29d-d2ea1c849f36 -->

Mama's first buka was built by asking a carpenter "make it like that one". The second came out different: a smaller counter, no back door. For the third she has a drawing with every measurement, and any carpenter can build it. When the drawing changes, she can see exactly what's different from what's standing.

**Where the picture stops working.** A drawing doesn't know what was actually built. Terraform's state does, which is why it can tell you that someone moved a wall without asking.

## Terms used in this lesson
<!-- bite: 5ddd742e-2151-4c1f-a1f1-1cf2b7a83c28 -->

1. **Provider**: This is the plugin that lets Terraform talk to one service's API, such as Hetzner Cloud or Cloudflare.
2. **Resource**: This is one block describing one real thing: a server, a firewall, a DNS record.
3. **State**: This is Terraform's record of which real resource each block created, with their ids and settings.
4. **Plan**: This is the list of changes Terraform would make to bring the real world in line with the files.
5. **Drift**: This is a difference between the files and the real world, caused by someone changing something by hand.
6. **cloud-init**: This is the first-boot script a new server runs once, used here to install k3s.

## Step 1: the files and the providers
<!-- bite: 37095a50-9841-425d-acc9-3b7208c36f1a -->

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
<!-- bite: f154d6bb-7b57-48b5-b488-c353f08e5905 -->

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
<!-- bite: 9eafdb2b-243c-4ba3-9527-0b088e1420eb -->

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
<!-- bite: 97baa446-58d0-4733-afcc-9d998c20516f -->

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

1. **`count = 3`**: one block, three servers, numbered by `count.index`. A fourth node is one character.
2. **`delete_protection`** means a mistaken `terraform destroy`, or a click in the website, can't delete them without first turning protection off, on purpose. The data servers also get `lifecycle { prevent_destroy = true }`, so even a plan that would replace them fails.
3. **`labels = { role = "node" }`**: the load balancer finds its targets by this label (step 5), so a fourth node joins it with no other change.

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

The data servers' `cloud-init/data.yaml` installs Docker and starts `compose.data.yaml`: the Postgres, replica, Redis and MinIO services from `compose.yaml`, with the primary on `10.0.1.20` and the replica on `10.0.1.21`.

## Step 5: the load balancer and DNS
<!-- bite: 971bf348-b311-416d-9bd5-5b9d423f7ebd -->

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

The load balancer only passes TCP through, so TLS still ends inside the cluster, where cert-manager gets the certificate (part 2). **`proxyprotocol = true`** sends the customer's real address along with each connection. Without it, every request would seem to come from the load balancer, and the rate limits would treat all of Lagos as one customer.

The DNS records point at the load balancer, with a 300-second TTL: the DNS and TLS lesson's server move, written as code. The old VPS keeps serving until its log goes quiet.

## Step 6: plan, review, apply
<!-- bite: f638aa9c-fc24-4f69-a5bd-81e2f6969a2c -->

```bash
cd infra
terraform init                 # downloads the providers, connects to the state bucket
terraform plan -out tfplan     # Plan: 17 to add, 0 to change, 0 to destroy.
terraform apply tfplan         # does exactly what that plan said, nothing else
terraform output               # the load balancer's addresses, the nodes' addresses
```

**Read the plan every time.** It marks each resource `+` (create), `~` (change in place), `-` (destroy), or `-/+` (destroy and create again). That last one, on a server, means the server and everything on its disk is replaced. Changing a server's `image` or its `user_data` does that. On a node it's survivable; on a data server, `prevent_destroy` stops it.

## Step 7: changes through pull requests
<!-- bite: d234a6fe-f92f-4665-9ba1-e97e920a10a4 -->

Nobody runs `apply` from a laptop once this works. `.github/workflows/infra.yml`:

![Changing infrastructure: a pull request runs terraform plan and posts what would change; merging to main waits for a person's approval, then applies exactly the plan that was reviewed; every night a plan with -detailed-exitcode reports drift (exit code 2) if someone changed something by hand](../../../images/ax-tf-flow.svg)

1. **On a pull request** touching `infra/`: `terraform fmt -check`, `terraform validate`, `terraform plan`, and the plan posted as a comment. Reviewers read what will happen, not only the file changes.
2. **On merge to main**: one job makes the plan and saves it; a second job, in a GitHub environment that needs your approval (like CI and Deployment 2's deploy), applies **that saved plan**. If anything changed between the plan you approved and the apply, Terraform refuses.
3. **Every night**: `terraform plan -detailed-exitcode`. Exit code 0 means nothing to change, 2 means the real world doesn't match the files. Someone clicked something. The job opens an issue, and the fix is a pull request either way: put the change in the files, or apply to undo it.

The CI job's cloud tokens are scoped as tightly as the providers allow, and the state bucket's key can read and write only that bucket.

## The Rust in this lesson
<!-- bite: 17a9b183-7093-467d-9ade-edda50277c4d -->

There is no Rust in this lesson — Terraform's files are HCL, and the cluster they build is language-blind. The two places this stack's code touches the infrastructure are worth naming: the images those servers run are the same four distroless images from Production Config and Docker 2 (built by CI and Deployment 1's pipeline, pulled by tag), and the programs on the data servers read their settings through the same `_FILE` convention — a Secret file mounted by Compose there, and by Kubernetes in part 2. Everything else here is servers, networks and DNS, deliberately ordinary.

## Your project so far
<!-- bite: 8d736bd9-9e17-47c1-ba07-f870f39e3a55 -->

```text
mama-put/
├── infra/                               ← NEW
│   ├── versions.tf · backend.tf         ← providers; state in R2, locked
│   ├── variables.tf · terraform.tfvars  ← location, types, admin_cidr, zone_id (no secrets)
│   ├── network.tf                       ← network, subnet, two firewalls
│   ├── servers.tf                       ← SSH key, 3 nodes (count), 2 data servers (prevent_destroy)
│   ├── lb.tf · dns.tf · outputs.tf      ← load balancer (PROXY protocol), A and AAAA, addresses out
│   └── cloud-init/k3s.yaml · data.yaml  ← k3s with embedded etcd and WireGuard; Docker and compose.data.yaml
├── compose.data.yaml                    ← NEW: Postgres, replica, Redis ×2, MinIO, on private addresses
└── .github/workflows/infra.yml          ← NEW: plan on PRs, approved apply on main, nightly drift check
```

Only the new and changed files are shown. `.terraform/`, `*.tfstate` and `tfplan` go in `.gitignore`; `.terraform.lock.hcl`, which pins the providers' exact versions, is committed.

## Common mistakes
<!-- bite: fc2b53e8-1211-46ab-847b-83dde61b34d6 -->

1. **State on a laptop, or in git.** Lost, or full of secrets for anyone to read. Use a private, locked, versioned bucket.
2. **Applying without reading the plan.** `-/+` on a server replaces it and its disk.
3. **Opening 80 and 443 on every node.** Only the load balancer needs to reach them, privately.
4. **Changing things by hand "just this once".** The next apply undoes it, or the drift check finds it. Change the files.
5. **Databases inside the cluster by default.** Possible, but Kubernetes replaces pods freely. Start with data on servers you control.

## Check your understanding
<!-- bite: a5ce429b-10d0-4b01-82b0-4129e7bae444 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1e605153" -->
   The files describe 17 resources and everything has been applied. You change `count = 3` to `count = 4` on the nodes. What does the plan say?

   - [x] 1 to add, 0 to change, 0 to destroy
   - [ ] 18 to add
   - [ ] 4 to add, 3 to destroy
   - [ ] 1 to add, and the load balancer target changes

   <details><summary>Answer</summary>

   1 to add. The state already holds nodes 0, 1 and 2, so only node 3 is new. The load balancer target selects by the label `role=node`, so it picks up the new node without its own block changing.

   </details>

2. <!-- q: open id="7bb8721e" -->
   Why must the state file never be committed to git, and why does it need a lock?

   <details><summary>Answer</summary>

   It holds secrets (here, the k3s token passed to each server, and more as the files grow), and git keeps every version forever for everyone with access. The lock stops two `apply` runs, from two people or a person and CI, changing the same resources at once and each writing a state that misses the other's changes.

   </details>

3. <!-- q: mcq id="04d9280c" -->
   A plan shows `-/+ hcloud_server.data[0]` because someone edited `data.yaml`. What happens?

   - [x] The plan fails, because `prevent_destroy` forbids replacing that server
   - [ ] The server is rebooted with the new script
   - [ ] The script runs again on the existing server
   - [ ] Nothing: cloud-init changes are ignored

   <details><summary>Answer</summary>

   It fails. Changing `user_data` means Terraform would destroy the server and create a new one, and `prevent_destroy` stops any plan that would destroy it. That's the point: the data server's disk holds Postgres. Make the change on the running server instead (and in the file, so a new server would match), or migrate the data first.

   </details>

4. <!-- q: open id="9c27978d" -->
   The nightly drift check exits with code 2. What happened, and what are the two right ways to fix it?

   <details><summary>Answer</summary>

   The real infrastructure no longer matches the files: someone changed something by hand, such as a firewall rule. Either put the change into the files through a pull request (if it should stay), or apply the files as they are to undo it (if it shouldn't). Either way, the files and the world agree again, and the change is reviewed.

   </details>

5. <!-- q: mcq id="563c9b40" -->
   Why does the load balancer use the PROXY protocol?

   - [x] So the cluster sees each customer's real address, not the load balancer's
   - [ ] So it can end TLS itself
   - [ ] So it can route by URL path
   - [ ] So the nodes need no firewall

   <details><summary>Answer</summary>

   It passes raw TCP, so without help every connection would appear to come from the load balancer's address. The PROXY protocol sends the original address at the start of each connection, and the cluster's ingress passes it on, so rate limits and logs see real customers.

   </details>

## Practice
<!-- bite: 501f535e-ba7b-4e2a-94ef-e191b7ae7274 -->

1. Write `infra/` and run `terraform plan` against a new cloud project. Read every line of the plan before applying.
2. Apply, then check: `kubectl get nodes` (with the kubeconfig from node 1) shows three ready nodes; the data servers answer on their private addresses only.
3. Add `infra.yml` with the plan comment, the approved apply and the nightly drift check.
4. Change a firewall rule by hand in the provider's website, run the drift check, and fix it with a pull request.

**Done when** `terraform plan` on a clean checkout says "No changes"; three nodes show `Ready` and a fourth appears with `count = 4` and one applied change; port 443 on a node's public address is refused from outside while `dig +short api.mamaput.example` returns the load balancer's address; and a manual change makes the nightly job exit with code 2.

## Before moving on
<!-- bite: a5f90792-edb5-4b97-a973-a6f458e79d54 -->

The servers now come from files: a private network, firewalls that open only what must be open, three cluster nodes and two data servers, a load balancer that keeps customers' real addresses, and DNS pointing at it. The state is locked and kept safe, changes go through reviewed plans, and drift gets caught.

Three nodes with nothing running on them are no use yet. Next, Mama Put moves onto them: copies spread across the nodes, rolled out one at a time, and moved by themselves when a node dies.

**Next:** [[backend/frameworks/axum/08-production/104-kubernetes-and-terraform-2|Kubernetes and Terraform 2: Mama Put on Kubernetes]]. Deployments, the headless Service the gateway already understands, cert-manager, and a rollout that replaces deploy.sh.

## Related
<!-- bite: 81c8f8ab-dd91-4802-920b-8f87bf640fe5 -->

- [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|Infrastructure as Code]] in the core: servers described in files
- [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning & Terraform]] in DevOps: Terraform in depth
- [[backend/frameworks/axum/08-production/102-ci-and-deployment-3|Previous: CI and Deployment 3]]

## About this lesson
<!-- bite: d8ae332e-5ce2-45d9-820d-f1e91d580bdd -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/096-kubernetes-and-terraform-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/102-ci-and-deployment-3|CI and Deployment 3]] (the 17-resource shape is unchanged: SSH key, private network and subnet, two firewalls, `count = 3` nodes and 2 protected data servers, label-selected load balancer with PROXY protocol, A/AAAA at TTL 300; the data servers run `compose.data.yaml` with Postgres, its replica from Read Replicas 1, both Redises, and Scaling Out 2's MinIO, at the same private addresses the services already use), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 103, part 1 of 2 on Kubernetes and Terraform, after CI and deployment, in [[backend/frameworks/axum/index|Axum]]. Covers what infrastructure as code is, Terraform's write, plan and apply, providers with tokens from the environment, remote state in a private, locked (`use_lockfile`), versioned S3-compatible bucket, a private network and firewalls that open only SSH and 6443 from your address, three k3s server nodes with `count` and cloud-init (embedded etcd, WireGuard between nodes), two protected data servers outside the cluster, a load balancer that finds nodes by label and passes the PROXY protocol, DNS records as code, reading plans (`-/+`), and changes through pull requests with an approved saved plan and a nightly drift check. Written against Terraform 1.10+, Hetzner Cloud and Cloudflare; not run yet.
