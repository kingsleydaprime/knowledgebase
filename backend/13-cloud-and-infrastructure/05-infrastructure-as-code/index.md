---
id: c7ce14ed-f235-41de-a6cd-7b9cd1f01c30
---

# Infrastructure as Code: Servers Described in Files

**Infrastructure as code means the servers, databases and networks a backend runs on are described in files kept with the code; a tool such as Terraform compares the files with what exists, shows the changes it would make, and makes them, so infrastructure is reviewed, repeated and rebuilt like code.**

## What infrastructure as code is
<!-- bite: b5027c9a-874b-49c1-a312-0b708f8c3bc1 -->

Mama Put's database, its network and the cluster it runs on have so far been made by running commands. Six months later, nobody remembers exactly which commands, a second environment for testing comes out slightly different, and a change someone made by hand in a console is invisible to everyone else.

With **infrastructure as code**, those things are written down in files, reviewed in pull requests like code, and made by a tool. **Terraform** is the common one. You write what you want in `.tf` files. `terraform plan` compares that with what exists and with its **state** (its record of what it made), and prints what it would add, change or destroy. `terraform apply` does it. Run it twice and the second time does nothing.

On AWS, Terraform's `aws` provider makes databases and load balancers. This lesson uses the `docker` provider against podman instead, so the same plan, apply, drift and replace can be seen on a laptop at no cost.

## Before you start
<!-- bite: 3d20ff4a-139e-4834-b4c5-56e7ceed5e25 -->

You should have finished [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|Kubernetes 2]], and have Terraform and podman installed. [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]] in the DevOps subject covers Terraform in depth.

After this lesson you will be able to:

1. Describe a network and a database in Terraform.
2. Read a plan, and tell a change from a replacement.
3. Find drift between the files and what exists.
4. Say what Terraform's state is and how a team keeps it.

## Where we stopped
<!-- bite: 9455af1d-e173-417a-9acc-3c8c728333b1 -->

The Kubernetes lab made its cluster with a script. Today we add `infra/main.tf`, which describes a network, the PostgreSQL image and a database container. The lab copies it to a temporary folder, so the state file never lands in the vault, and runs Terraform against podman's socket.

## Think of it like this
<!-- bite: 924b5716-7e66-4199-b5f5-fe81ee71a83d -->

Mama Put used to set up each new kitchen from memory: "a big pot here, the gas over there". Every kitchen came out a bit different, and when something broke nobody knew what it was supposed to look like.

Now she keeps a drawing of the kitchen. A builder looks at the drawing, looks at the room, and says "I'll need to add a pot and move the gas" before touching anything. If a cook moves the gas by hand, the builder notices next time and offers to put it back where the drawing says.

Changing the gas from small bottles to a big tank isn't a move, it's out with the old and in with the new, and the builder says so before he starts.

**Where the picture stops working.** The builder keeps a notebook of what he built. If the notebook is lost, he no longer knows the kitchen is his, and may try to build a second one. Terraform's state is that notebook.

## Terms used in this lesson
<!-- bite: 203ce1bf-15dd-4752-a0e6-382e2667c3fc -->

1. **Infrastructure as code (IaC)**: This is describing infrastructure in files that a tool applies, instead of making it by hand.
2. **Provider**: This is a Terraform plugin that knows how to talk to one platform, such as `aws` or `docker`.
3. **Resource**: This is one thing Terraform manages, such as a network or a container.
4. **Plan**: This is Terraform's list of what it would add, change, replace or destroy to make reality match the files.
5. **State**: This is Terraform's record of what it has made and their ids. Teams keep it in a shared, locked store such as an S3 bucket.
6. **Drift**: This is a difference between what the files say and what exists, usually from a change made by hand.

## Step 1: the description
<!-- bite: 61d5945b-5c12-4181-9828-1f83dc828686 -->

Create `infra/main.tf`:

```hcl
# Mama Put's database and its network, described instead of made by hand. Terraform compares this file with
# what exists (and with its state file), and plans the changes that would make them match.
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.0" }
  }
}

# On a laptop the "cloud" is podman, through its Docker-compatible socket; on AWS this would be the aws provider.
provider "docker" {
  host = var.docker_host
}

variable "docker_host" { type = string }
variable "postgres_version" {
  type    = string
  default = "18-alpine"
}
variable "db_port" {
  type    = number
  default = 25432
}

resource "docker_network" "mama_put" {
  name = "mama-put-lab"
}

resource "docker_image" "postgres" {
  name         = "docker.io/library/postgres:${var.postgres_version}"
  keep_locally = true
}

resource "docker_container" "db" {
  name  = "mama-put-lab-db"
  image = docker_image.postgres.image_id
  env   = ["POSTGRES_PASSWORD=lab-only", "POSTGRES_DB=mama_put"]
  networks_advanced { name = docker_network.mama_put.name }
  ports {
    internal = 5432
    external = var.db_port
    ip       = "127.0.0.1"
  }
}

output "database_url" {
  value     = "postgres://postgres:lab-only@127.0.0.1:${var.db_port}/mama_put"
  sensitive = true
}
```

1. **Resources refer to each other**: the container uses `docker_network.mama_put.name` and `docker_image.postgres.image_id`, so Terraform knows to make the network and the image first.
2. **Variables** let one description make several environments: a different port or version, from the command line or a file.
3. **The output** is marked `sensitive`, so the password isn't printed in logs.

**Done when** `infra/main.tf` exists.

## Step 2: plan, then apply
<!-- bite: 05b1c3d2-8e0c-491d-9416-478c3561a88b -->

Run `terraform init` (it downloads the provider), then `terraform plan`, then `terraform apply`.

<details><summary>What you should see</summary>

The plan lists 3 to add, 0 to change, 0 to destroy, and nothing exists yet. Apply makes them, and `pg_isready` in the container answers. In a team, the plan is what's reviewed: it's posted on the pull request, read like a diff, and applied only after approval.

</details>

**Done when** the database answers.

## Step 3: nothing to do
<!-- bite: 6a80fc7d-9aef-47d0-b83f-af83e5ae04fa -->

Run `terraform plan` again.

<details><summary>What you should see</summary>

"No changes." Terraform describes an end state, not steps, so applying the same files again changes nothing. That's what lets a pipeline apply on every merge.

</details>

![Terraform compares the .tf files, its state and what actually exists, and plans only the difference: everything the first time, nothing the second](../../images/bk-plan.svg)

**Done when** the second plan had no changes.

## Step 4: drift
<!-- bite: 039ba787-22cb-45b8-8712-2c68637f30d1 -->

Delete the database container by hand with `podman rm -f`, then plan.

<details><summary>What you should see</summary>

1 to add: Terraform noticed the container is gone and would make it again. With a real cloud, drift is usually someone "quickly" changing a setting in the console during an incident. Running `plan` on a schedule and alerting when it isn't empty catches it. Apply again to put it back.

</details>

**Done when** the plan showed the missing container.

## Step 5: a change that replaces
<!-- bite: 7a7b37fe-05bf-4535-bb28-40b8168afac1 -->

Plan with `-var postgres_version=17-alpine`. Don't apply it.

<details><summary>What you should see</summary>

The container "must be replaced": destroyed and made again. A container's image can't be changed in place, and the same is true of many cloud settings (a database's engine version in some services, a disk's type, a subnet). For a database, "replace" can mean "delete all the data". Read every plan for `must be replaced` and `destroy` before applying, and protect important resources with `lifecycle { prevent_destroy = true }`.

</details>

![Two kinds of change in a plan: an update in place, such as an environment variable on some resources, and a replacement, destroy then create, such as a new image version](../../images/bk-replace.svg)

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py infrastructure-as-code/typescript` runs Terraform in a temporary folder against podman, runs the checks, destroys everything, and checks this page still shows the same code. It needs Terraform and podman's socket (`systemctl --user start podman.socket`).

**Done when** you've seen a planned replacement.

## Step 6: your turn
<!-- bite: c8b11474-ec93-4cbd-b449-42cab406264b -->

On your own, without the lab: write a `backend` block that keeps this state in an S3 bucket with locking, and list what goes wrong if two teammates each keep their own local state for the same infrastructure.

<details><summary>What you should see</summary>

`terraform { backend "s3" { bucket = "mama-put-terraform-state", key = "prod/infra.tfstate", region = "eu-west-1", use_lockfile = true, encrypt = true } }`. With two local states, each teammate's Terraform thinks it alone made the resources: one's apply can create duplicates or destroy what the other made, plans disagree, and nobody's state matches reality. A shared, locked state means one apply at a time and one record. State also holds secrets in plain text (here, the database password), so the bucket must be private and encrypted, and state files never go in git.

</details>

**Done when** you have the block and at least two problems.

## Check your understanding
<!-- bite: 46b04408-32b5-48d4-a350-bbcc84bd4179 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ad49d6e4" -->
   You run `terraform apply` twice in a row with no changes to the files. What does the second one do?

   - [ ] makes a second copy of everything
   - [x] nothing: the plan finds no difference
   - [ ] destroys and recreates everything
   - [ ] fails because the resources exist

   <details><summary>Answer</summary>

   Terraform plans the difference between the files and what exists. With none, there's nothing to do.

   </details>

2. <!-- q: mcq id="8d629d38" -->
   A plan says `-/+ resource "aws_db_instance" "main"` and "must be replaced". What does that mean for the database?

   - [ ] a setting will be changed in place
   - [x] it will be destroyed and a new one created, which can lose its data unless restored from a backup
   - [ ] it will be restarted
   - [ ] nothing, until you approve it in AWS

   <details><summary>Answer</summary>

   Some changes can't be made in place. Read plans for replacements and destroys, and protect databases with `prevent_destroy`.

   </details>

3. <!-- q: exact id="6c126d93" answer="1" -->
   Terraform manages 3 resources. Someone deletes one by hand. How many resources does the next plan want to add?

   <details><summary>Answer</summary>

   1: the one missing. The other two still match.

   </details>

4. <!-- q: mcq id="df336cce" -->
   Why shouldn't the state file be committed to git?

   - [ ] it's too big
   - [x] it can contain secrets in plain text, and copies in git go out of date and get used by mistake
   - [ ] Terraform deletes it after each run
   - [ ] git can't store JSON

   <details><summary>Answer</summary>

   State records every resource's attributes, passwords included. Keep it in an encrypted, private, locked backend.

   </details>

5. <!-- q: open id="070f8f0e" -->
   During an incident, a teammate raised the database's maximum connections in the cloud console. A week later, a routine `terraform apply` for an unrelated change put the old value back, and the incident happened again. Explain what went wrong and how a team avoids it.

   <details><summary>Answer</summary>

   The console change was drift: the files still said the old value, so the next apply, correctly from Terraform's point of view, made reality match the files. The fix in the console was never written down. Avoid it by making the change in the `.tf` files, even during an incident (a small pull request, applied quickly), or, if a console change is unavoidable, putting it in the files straight after. Running `terraform plan` on a schedule and alerting when it isn't empty finds drift before an apply undoes it, and reading the plan before every apply would have shown "max_connections: 400 → 100" on a change that was supposed to be unrelated.

   </details>

## Before moving on
<!-- bite: 01fe77c9-22cf-4de3-9b96-1b64922ce53c -->

Terraform makes the infrastructure, and something has to run it, the tests and the image build on every change, the same way every time. [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|CI/CD 1]] builds that pipeline.

## Related
<!-- bite: e614c982-da6b-4518-afb8-0047ee726132 -->

- [[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Provisioning and Terraform]]: Terraform in depth.
- [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|A Cloud Provider]]: what the `aws` provider would make for Mama Put.
- [[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]: keeping secrets out of files, now including state.

## About this lesson
<!-- bite: 01415435-7d4f-4c7b-a17c-13e4bae90c63 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 13.
- **Checked (once run):** the lab copies `infra/` to a temporary folder and runs Terraform with the `kreuzwerker/docker` provider against podman's socket, and asserts: the first plan is 3 to add and nothing exists; after apply, `pg_isready` answers; the next plan says "No changes"; after deleting the container by hand, the plan has 1 to add; planning with `postgres_version=17-alpine` shows a replacement. Everything is destroyed at the end. Step 6 is the learner's own and isn't in the lab.
