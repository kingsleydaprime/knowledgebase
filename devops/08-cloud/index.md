# Cloud

**A cloud provider rents out computing, storage, networking and databases over the internet, so you pay for servers by the hour instead of buying them.**

The section starts provider-neutral, then goes into AWS.

## What you'll be able to do

By the end of this section you will be able to:

- compare AWS, Azure and Google Cloud and their core service categories: compute, storage, network, database;
- explain the shared-responsibility model and how cloud billing works;
- decide when serverless functions or managed containers are the right call;
- upload files straight from a browser to S3-compatible storage with presigned URLs, and say why egress cost drives the provider choice;
- choose a cloud database, and work out its downtime, its lost data and its replicas;
- plan a move to the cloud, and cut the bill;
- decide if work belongs near the user, in one cloud or in two;
- find your way around the main AWS services: EC2, S3, IAM and VPC.

## Reading order

1. [[devops/08-cloud/01-cloud-fundamentals|01 — Cloud Fundamentals]] — what "the cloud" is, the AWS/Azure/GCP landscape, the core service categories (compute, storage, network, database), the shared-responsibility model, and how billing works
2. [[devops/08-cloud/02-serverless|02 — Serverless]] — FaaS (Lambda, Azure/GCP Functions), managed containers, and when serverless is and isn't the right call
3. [[devops/08-cloud/03-object-storage-and-direct-uploads|03 — Object Storage & Direct Uploads]] — S3-compatible storage, presigned browser uploads, CORS vs public access, and why egress drives the provider choice
4. [[devops/08-cloud/04-cloud-databases|04 — Cloud Databases]]: what the provider does for you, choosing a family, standby and backups, read replicas, shards, and paying by the hour or by the request
5. [[devops/08-cloud/05-cloud-migration-management-and-cost|05 — Cloud Migration, Management and Cost]]: seven ways to move, how long the copy takes, moving a live database, the tools that keep an account in order, and cutting the bill
6. [[devops/08-cloud/06-edge-computing-and-multi-cloud|06 — Edge Computing and Multi-Cloud]]: what distance costs, CDNs, working at the edge or in the cloud, and when two clouds are worth it
7. [[devops/08-cloud/aws-cloud-reference|AWS Reference]] — the AWS-specific deep reference (EC2, S3, IAM, VPC, and friends)

## Related
- [[devops/10-orchestration/index|Orchestration]] — managed Kubernetes runs on these providers
- [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns]] — architecting *on* the cloud for resilience and scale
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** beginner to intermediate.
- **Sources:** written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
