---
id: 873067b3-dabc-4d28-8c4f-9ec6425fea11
---

# A Cloud Provider: Mama Put on AWS

**A cloud provider rents you the pieces this course built by hand as managed services, a database it backs up, a cache, a queue, a load balancer, a place to run containers, so the work moves from running them to choosing and configuring them, and paying for them by the hour.**

## What a cloud provider gives you
<!-- bite: 166b003f-e074-4aef-ba51-a8b8afae0f0f -->

Sections 09 to 13 ran PostgreSQL, Redis, RabbitMQ, a load balancer and a Kubernetes cluster yourself. Each needs someone to patch it, back it up, replace a dead disk at 2 a.m. and scale it before Black Friday. A **managed service** is one the provider runs for you: you ask for "PostgreSQL 18, 2 vCPU, backed up daily, a standby in another data centre", and they keep it that way.

**AWS** (Amazon Web Services) is the largest provider; Azure and Google Cloud have the same pieces under other names, and section 10 already used Azure Service Bus. This lesson maps every part of Mama Put onto AWS, says what each choice gives up, and costs it. It has no lab, because running it needs an account and a card; the hands-on part is a plan you write and price yourself.

## Before you start
<!-- bite: 41cf919a-d3f6-423e-9c00-e33fc56d5558 -->

You should have finished [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|CI/CD 2]]. [[devops/08-cloud/index|Cloud]] in the DevOps subject, and its [[devops/08-cloud/aws-cloud-reference|AWS reference]], cover the provider in depth.

After this lesson you will be able to:

1. Name the managed service that replaces each part of Mama Put.
2. Say what a region and an availability zone are, and what each protects against.
3. Lay out the network so only the load balancer faces the internet.
4. Estimate a monthly bill and find its surprises.

## Where we stopped
<!-- bite: 7652008c-6980-42dd-8cb3-b5d35b5ea60e -->

Mama Put builds, tests and deploys itself, onto infrastructure described in Terraform, so far pointing at podman on a laptop. Today the same descriptions point at AWS, on paper.

## Think of it like this
<!-- bite: c848ea8b-a53c-4c6b-8262-062fca8dd0d7 -->

Mama Put has been building her own kitchens: laying the gas pipes, fixing the fridges, mending the roof. Now she rents space in a food court. The landlord keeps the gas on, the fridges cold and the roof dry. She brings her recipes and her cooks.

She pays by the month for every stall and fridge she rents, whether it's busy or not. And some things cost more than she expected: the landlord charges for every crate carried out of the building.

**Where the picture stops working.** In a food court you can see the meter. In the cloud, a setting left on by mistake, or a service talking to another across zones, quietly costs money every hour until someone reads the bill.

## Terms used in this lesson
<!-- bite: 2637d2ef-1868-4539-b0c0-575fd5348a42 -->

1. **Managed service**: This is a service the provider runs for you, such as a database it patches and backs up.
2. **Region**: This is a part of the world where the provider has data centres, such as `eu-west-1` in Ireland or `af-south-1` in Cape Town.
3. **Availability zone (AZ)**: This is one or more data centres in a region, with their own power and network. Running in two zones survives losing one.
4. **VPC (virtual private cloud)**: This is your own private network inside the provider, split into public and private subnets.
5. **Egress**: This is data leaving the provider's network, or crossing between zones, which is charged by the gigabyte.

## Mama Put, piece by piece
<!-- bite: 46b85c80-c67d-4814-a14d-c8d7fa8e37ad -->

Each thing this course ran by hand, and the AWS service that replaces it:

1. **The API containers** (sections 11 and 13): **ECS on Fargate** runs containers without servers to manage, or **EKS** gives you Kubernetes itself, as in [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|Kubernetes 1]]. ECS is simpler; EKS is portable and costs about $73 a month for the control plane alone.
2. **The load balancer** (section 11): an **Application Load Balancer**, with health checks and draining built in, and TLS certificates from **ACM**.
3. **PostgreSQL** (sections 05 to 07): **RDS for PostgreSQL**, with automatic backups, point-in-time restore, and a Multi-AZ standby that takes over if the primary's zone fails. Read replicas, as in [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]], are one setting.
4. **Redis** (section 09): **ElastiCache** for Redis or Valkey.
5. **Queues and events** (section 10): **SQS** for job queues, with dead-letter queues built in; **SNS** or **EventBridge** for events to many subscribers; **Amazon MQ** if you want RabbitMQ itself, or **MSK** for Kafka.
6. **Uploaded photos**: **S3**, object storage, as in [[devops/08-cloud/03-object-storage-and-direct-uploads|Object Storage and Direct Uploads]].
7. **Secrets** ([[backend/08-cross-cutting/03-configuration-and-secrets/index|Configuration and Secrets]]): **Secrets Manager**, read by the containers at start.
8. **Logs and metrics** (section 14): **CloudWatch**.
9. **Images** (section 13): **ECR**, a private container registry the pipeline pushes to.

## The network
<!-- bite: 9531c065-4f0e-459d-85c6-075bef54580f -->

![Mama Put on AWS: the load balancer in public subnets in two zones; ECS tasks, RDS with a standby, and ElastiCache in private subnets; a NAT gateway for outbound calls](../../images/bk-aws.svg)

Only the load balancer sits in **public subnets**, reachable from the internet. The containers, the database and the cache sit in **private subnets** with no public address, as in [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the front door is the only door. **Security groups** say who may talk to whom: the load balancer may reach the containers on port 3000, the containers may reach the database on 5432, and nothing else may. Everything runs in two availability zones, so a zone failing takes out half the containers and the database's standby takes over, not the whole site.

Containers in private subnets that call outside services, such as a payment provider or an SMS gateway, go out through a **NAT gateway**, which is one of the bill's classic surprises.

## What it costs
<!-- bite: 1c0ce587-7a38-4ee3-a5e0-ffa3cd4725a2 -->

Rough monthly prices for a small Mama Put in one region, on demand, as of 2025; check the [AWS Pricing Calculator](https://calculator.aws/) for today's figures and your region:

1. **3 Fargate tasks** (0.5 vCPU, 1 GB each, all month): about $55.
2. **Application Load Balancer**: about $20, plus a little for traffic.
3. **RDS PostgreSQL**, `db.t4g.small`, Multi-AZ, 50 GB: about $60.
4. **ElastiCache**, one small node: about $15.
5. **NAT gateway**: about $35 before any data, plus about $0.045 for every GB through it. Often the line nobody planned for.
6. **SQS, S3, Secrets Manager, CloudWatch, ECR** at this size: a few dollars to a few tens, mostly logs.

That's roughly $200 a month before data transfer. Three things make cloud bills grow faster than traffic: data out to the internet and across zones, logs nobody reads but everyone keeps, and resources left running after an experiment. Tag every resource with its owner and purpose, set a **budget alert**, and destroy what Terraform made for a test with `terraform destroy`.

A single small server (a VPS, as in [[devops/04-vps/vps-setup|the DevOps VPS guide]]) running the same containers with Docker Compose costs a fraction of this, without the standby, the managed backups or the second zone. For a new product with a handful of customers, that can be the right choice; move to managed services when an outage or a lost backup would cost more than the bill.

## Your turn
<!-- bite: ca8de1fa-5406-4619-960e-8149621af173 -->

On your own, using the pricing calculator and the AWS reference:

1. Write Mama Put's AWS plan as a list: each service, its size, the zone layout, and what talks to what.
2. Price it in the calculator, in the region nearest your customers (`af-south-1` for Lagos is newer and pricier than `eu-west-1`; compare both, with the latency each would give).
3. Write the Terraform for one piece, the RDS database with Multi-AZ, backups and `prevent_destroy`, using the `aws` provider. Run `terraform plan` only if you have an account, and never `apply` without a budget alert in place.
4. Name the line on your estimate most likely to surprise you in month three, and how you'd watch it.

<details><summary>What you should see</summary>

A plan with the load balancer as the only public piece; containers, database and cache in private subnets across two zones; a secrets store; and a registry. An estimate of the order of $150 to $300 a month at this size, with data transfer and NAT as the uncertain lines, and `af-south-1` costing more but answering Lagos customers in a fraction of the time `eu-west-1` takes. An `aws_db_instance` with `multi_az = true`, `backup_retention_period = 7`, `storage_encrypted = true`, `deletion_protection = true` and `lifecycle { prevent_destroy = true }`, and a password from Secrets Manager, not in the file. The surprise is usually egress or logs; watch it with a budget alert per service tag and a monthly look at Cost Explorer.

</details>

**Done when** you have a costed plan, the Terraform for the database, and one line you'll watch.

## Check your understanding
<!-- bite: 6bd0832e-42a3-4fa8-b575-3f58b39af1e0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d1b5c7e" -->
   Mama Put's database runs Multi-AZ. What does that protect against?

   - [ ] a bug that deletes every order
   - [x] the data centre zone holding the primary failing: a standby in another zone takes over
   - [ ] the whole region going down
   - [ ] slow queries

   <details><summary>Answer</summary>

   A standby copies every write and takes over if the primary's zone fails. It copies a bad `DELETE` just as faithfully, so backups and point-in-time restore protect against mistakes, and only another region protects against losing a region.

   </details>

2. <!-- q: mcq id="9a4f0e13" -->
   Why do the containers and database sit in private subnets?

   - [ ] private subnets are cheaper
   - [x] so nothing on the internet can reach them; only the load balancer can, on the ports security groups allow
   - [ ] AWS requires it for databases
   - [ ] for faster disks

   <details><summary>Answer</summary>

   A database with a public address is one leaked password away from anyone. With one public front door, everything else can be reached only from inside.

   </details>

3. <!-- q: exact id="6c8e2b90" answer="45" -->
   A NAT gateway charges about $0.045 for every GB through it. Mama Put's containers send 1,000 GB a month through it. About how many dollars is that, before the gateway's own hourly charge?

   <details><summary>Answer</summary>

   1,000 × $0.045 = $45 a month, on top of about $35 for the gateway itself. Calls to AWS services like S3 can skip the NAT through a VPC endpoint, which is often the cheapest fix.

   </details>

4. <!-- q: mcq id="e17d3a5f" -->
   Which AWS service replaces section 10's job table and its dead-letter handling most directly?

   - [ ] S3
   - [x] SQS, with a redrive policy to a dead-letter queue
   - [ ] RDS
   - [ ] CloudWatch

   <details><summary>Answer</summary>

   SQS has visibility timeouts (leases), a maximum receive count and dead-letter queues built in, the same ideas as sections 10's job table and Dead-Letter Queues 1.

   </details>

5. <!-- q: open id="b3f6a280" -->
   Mama Put has 40 customers a day and two developers. A teammate proposes EKS, Multi-AZ RDS, ElastiCache and MSK from day one, "so we never have to migrate". Give the case against, and what you'd start with.

   <details><summary>Answer</summary>

   That setup costs several hundred dollars a month (EKS's control plane and MSK alone are well over $100) and needs Kubernetes and Kafka skills to run, for traffic one small server handles easily. Two developers would spend their time operating infrastructure instead of building the product. Start smaller: containers on ECS Fargate or one VPS with Compose, RDS single-AZ with automated backups (or Multi-AZ once an hour's outage would hurt), Redis only once a cache is needed, and SQS instead of Kafka. Keep it all in Terraform so moving up is a change to files, not a rebuild. Migrating later is a known, bounded cost; paying for unused capacity and complexity every month isn't.

   </details>

## Before moving on
<!-- bite: a13ef39f-a5e8-450c-8a4e-5b0020a196f2 -->

Mama Put is now an image, run cleanly, kept running by Kubernetes, on infrastructure written as code, shipped by a pipeline without downtime, and mapped onto a cloud. Its services still each do their own retries, timeouts and encryption between each other, in code. The last two lessons of the section move that out of the code, into a service mesh.

**Next:** [[backend/13-cloud-and-infrastructure/09-service-mesh-1/index|Service Mesh 1: What a Sidecar Takes Off Your Code]]: a sidecar built by hand, measured.

## Related
<!-- bite: 4ff158ee-1219-4484-89e1-a700ba2e0cb0 -->

- [[devops/08-cloud/index|Cloud]] and the [[devops/08-cloud/aws-cloud-reference|AWS reference]] in the DevOps subject.
- [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|Infrastructure as Code]]: Terraform, now with the `aws` provider.
- [[backend/10-messaging-and-async/07-azure-service-bus/index|Azure Service Bus]]: a managed broker from another provider.

## About this lesson
<!-- bite: 80c19524-282f-4c2d-9a84-ec85dd9cbd90 -->

- **No lab:** running this needs an AWS account and costs money, so the hands-on part is a plan, a priced estimate and one piece of Terraform, checked by you rather than by a lab.
- **Level:** intermediate. Backend section 13.
- **Prices:** approximate on-demand figures for 2025 in `eu-west-1`, for orientation only; the pricing calculator is the source to trust, and prices change.
