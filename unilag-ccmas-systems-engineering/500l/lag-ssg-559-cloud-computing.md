---
id: e93cd08d-0329-474e-8244-45e5fd82deb9
kind: guide
---

# LAG-SSG 559: Cloud Computing

**This page is the contents of LAG-SSG 559: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 500 Level, first semester
- **Units:** 3
- **Status:** Elective
- **Option:** Option 2: Artificial Intelligence and Machine Learning Systems

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[devops/08-cloud/01-cloud-fundamentals|Cloud computing and its architecture]]**
   - [[devops/08-cloud/01-cloud-fundamentals#What "the cloud" actually is|What "the cloud" actually is]]
   - [[devops/08-cloud/01-cloud-fundamentals#The provider landscape|The provider landscape]]
   - [[devops/08-cloud/01-cloud-fundamentals#The core service categories|The core service categories]]
   - [[devops/08-cloud/01-cloud-fundamentals#The shared responsibility model|The shared responsibility model]]
   - [[devops/08-cloud/01-cloud-fundamentals#Billing — the part that bites|Billing — the part that bites]]
   - [[devops/08-cloud/01-cloud-fundamentals#Regions and availability zones|Regions and availability zones]]
2. **[[devops/00-the-physical-layer/02-virtualisation-and-hypervisors|Virtualisation]]**
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#What virtualisation is|What virtualisation is]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#The idea|The idea]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#Type 1 and Type 2|Type 1 and Type 2]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#What the hardware does for you|What the hardware does for you]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#Oversubscription — the economics, and the trap|Oversubscription — the economics, and the trap]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#VMs and containers are not the same tool|VMs and containers are not the same tool]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#What virtualisation actually bought|What virtualisation actually bought]]
   - [[devops/00-the-physical-layer/02-virtualisation-and-hypervisors#The honest cost|The honest cost]]
3. **[[devops/03-docker/index|Containerisation]]**
   - [[devops/03-docker/index#What you'll be able to do|What you'll be able to do]]
   - [[devops/03-docker/index#Reading order|Reading order]]
4. **[[devops/08-cloud/03-object-storage-and-direct-uploads|Cloud infrastructure: storage, networking and compute]]**
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#What direct uploads are|What direct uploads are]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#1. The S3 API Is a Standard, Not a Product|1. The S3 API Is a Standard, Not a Product]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#2. Never Proxy Uploads Through Your API|2. Never Proxy Uploads Through Your API]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#3. CORS — The Failure Everyone Hits Once|3. CORS — The Failure Everyone Hits Once]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#4. Public Read Is a Separate Setting from CORS|4. Public Read Is a Separate Setting from CORS]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#5. Big Files: Multipart and Async Processing|5. Big Files: Multipart and Async Processing]]
   - [[devops/08-cloud/03-object-storage-and-direct-uploads#6. Checklist for a New Bucket|6. Checklist for a New Bucket]]
5. **[[devops/06-secret-management/index|Cloud security]]**
   - [[devops/06-secret-management/index#What you'll be able to do|What you'll be able to do]]
   - [[devops/06-secret-management/index#Reading order|Reading order]]
6. **[[devops/11-delivery-and-advanced/04-cloud-design-patterns|Developing, deploying and scaling cloud applications]]**
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#What cloud design patterns are|What cloud design patterns are]]
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#The premise: the cloud fails, by design|The premise: the cloud fails, by design]]
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#Availability & resilience patterns|Availability & resilience patterns]]
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#Scalability & data patterns|Scalability & data patterns]]
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#Management & monitoring patterns|Management & monitoring patterns]]
   - [[devops/11-delivery-and-advanced/04-cloud-design-patterns#The through-line|The through-line]]
7. **[[devops/08-cloud/04-cloud-databases|Cloud databases]]**
   - [[devops/08-cloud/04-cloud-databases#What a cloud database is|What a cloud database is]]
   - [[devops/08-cloud/04-cloud-databases#Who does what?|Who does what?]]
   - [[devops/08-cloud/04-cloud-databases#The families|The families]]
   - [[devops/08-cloud/04-cloud-databases#Choosing one on one page|Choosing one on one page]]
   - [[devops/08-cloud/04-cloud-databases#When the machine dies: a standby|When the machine dies: a standby]]
   - [[devops/08-cloud/04-cloud-databases#Worked example 1: one copy or two?|Worked example 1: one copy or two?]]
   - [[devops/08-cloud/04-cloud-databases#A copy is not a backup|A copy is not a backup]]
   - [[devops/08-cloud/04-cloud-databases#Worked example 2: what do we lose?|Worked example 2: what do we lose?]]
   - [[devops/08-cloud/04-cloud-databases#Many readers: read replicas|Many readers: read replicas]]
   - [[devops/08-cloud/04-cloud-databases#Worked example 3: how many copies?|Worked example 3: how many copies?]]
   - [[devops/08-cloud/04-cloud-databases#Too many writes: sharding|Too many writes: sharding]]
   - [[devops/08-cloud/04-cloud-databases#Worked example 4: one more shard|Worked example 4: one more shard]]
   - [[devops/08-cloud/04-cloud-databases#When the line between two copies is cut|When the line between two copies is cut]]
   - [[devops/08-cloud/04-cloud-databases#Worked example 5: pay by the hour, or by the request?|Worked example 5: pay by the hour, or by the request?]]
   - [[devops/08-cloud/04-cloud-databases#Keeping it safe|Keeping it safe]]
8. **[[devops/08-cloud/05-cloud-migration-management-and-cost|Cloud migration, management tools and cost management]]**
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#What cloud migration is|What cloud migration is]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Seven ways to move|Seven ways to move]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#The plan, step by step|The plan, step by step]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#How long will the copy take?|How long will the copy take?]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Worked example 1: 900 GB of receipts|Worked example 1: 900 GB of receipts]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Moving a live database|Moving a live database]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Tools that keep the account in order|Tools that keep the account in order]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Where the money goes|Where the money goes]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Worked example 2: is the cloud cheaper for PayFees?|Worked example 2: is the cloud cheaper for PayFees?]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Right-sizing|Right-sizing]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Worked example 3: a machine that yawns|Worked example 3: a machine that yawns]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Promise, or pay by the hour?|Promise, or pay by the hour?]]
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Worked example 4: the test machine|Worked examples]] (2)
   - [[devops/08-cloud/05-cloud-migration-management-and-cost#Cost on one page|Cost on one page]]
9. **[[devops/05-ci-cd/index|Cloud DevOps]]**
   - [[devops/05-ci-cd/index#What you'll be able to do|What you'll be able to do]]
   - [[devops/05-ci-cd/index#Reading order|Reading order]]
   - [[devops/05-ci-cd/index#Where neighbouring topics live|Where neighbouring topics live]]
10. **[[devops/09-infrastructure-as-code/01-provisioning-and-terraform|Infrastructure as code]]**
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#What infrastructure as code is|What infrastructure as code is]]
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#Infrastructure as Code — the idea|Infrastructure as Code — the idea]]
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#Two disciplines: provisioning vs configuration|Two disciplines: provisioning vs configuration]]
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#Terraform|Terraform]]
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#The provisioning landscape|The provisioning landscape]]
   - [[devops/09-infrastructure-as-code/01-provisioning-and-terraform#Where IaC runs|Where IaC runs]]
11. **[[devops/08-cloud/02-serverless|Serverless computing]]**
   - [[devops/08-cloud/02-serverless#What serverless means|What serverless means]]
   - [[devops/08-cloud/02-serverless#The FaaS model|The FaaS model]]
   - [[devops/08-cloud/02-serverless#The cold-start tradeoff|The cold-start tradeoff]]
   - [[devops/08-cloud/02-serverless#When serverless fits — and when it doesn't|When serverless fits — and when it doesn't]]
12. **[[devops/08-cloud/06-edge-computing-and-multi-cloud|Edge computing and multi-cloud strategies]]**
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#What edge computing is|What edge computing is]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Distance is time|Distance is time]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Worked example 1: Lagos to London|Worked example 1: Lagos to London]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#A CDN: the kiosk on the street|A CDN: the kiosk on the street]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Worked example 2: nine in ten|Worked example 2: nine in ten]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#The steps between you and the cloud|The steps between you and the cloud]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Why else? Four good reasons|Why else? Four good reasons]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Worked example 3: twenty cameras at a toll gate|Worked example 3: twenty cameras at a toll gate]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Near and slow, or far and fast?|Near and slow, or far and fast?]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Worked example 4: is that a cracked bottle?|Worked example 4: is that a cracked bottle?]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Hybrid and multi-cloud|Hybrid and multi-cloud]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Worked example 5: does a second cloud help?|Worked example 5: does a second cloud help?]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#The price of two clouds|The price of two clouds]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Staying free to leave, without paying for two|Staying free to leave, without paying for two]]
   - [[devops/08-cloud/06-edge-computing-and-multi-cloud#Deciding on one page|Deciding on one page]]

## Whole papers and mock exams

For timed practice, sit a whole paper closed-book, then mark it with the worked answers.

- [[unilag-ccmas-systems-engineering/500l/lag-ssg-559-mock-exam-1|Mock Exam 1: a bakery's bill, 24 sleepy servers, and marks that the wrong student saw]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-559-mock-exam-2|Mock Exam 2: a guest book that forgot, a password on the internet, and result day]]
- [[unilag-ccmas-systems-engineering/500l/lag-ssg-559-mock-exam-3|Mock Exam 3: a clinic's reminders, a queue at lunch time, and a tomato on a belt]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
