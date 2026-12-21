---
id: 87aff4cb-0739-46cb-b7fc-594482716e87
---

# Operating a Database 3: Security and Choosing a Database

**Database security is limiting who can connect and what each user may do, and protecting the data at rest, in transit and in backups.**

## Before you start
<!-- bite: 599013b2-aae5-401a-9797-3e9e8e7c257e -->

You should have read [[databases/36-operating-a-database-2|36 — Operating a Database 2: ORMs, N+1 and Monitoring]], which covered the N+1 problem and other ORM traps, and monitoring connections, bloat and slow queries. This lesson carries straight on from it.

## What database security is
<!-- bite: 89ba982f-50fb-41a9-bdce-3acea5e7276b -->

Operating a Database 2 found slow queries and watched the database. How do you keep it safe, and how do you choose a database in the first place?

## Security
<!-- bite: 8a57ca9f-1ef1-4de4-9d0f-581424f1cc48 -->

**The basics, stated because they're skipped:**

**Parameterised queries, always.** String concatenation into SQL is SQL injection, and it remains the top web vulnerability after twenty-five years. **ORMs and prepared statements do this correctly by default; `f"SELECT ... {user_input}"` does not.** → [[cybersecurity/04-web-security/index|Web Security]]

## Least privilege and separate users
<!-- bite: f1804070-21ca-474f-8e52-eb0bbb8be823 -->

Parameterised queries first (below), then the privilege shape: the application user gets data rights, not superuser and not DDL; migrations run as a different user entirely.

**Least privilege.** The application user needs `SELECT`/`INSERT`/`UPDATE`/`DELETE`, not `SUPERUSER` and not DDL. **Separate the migration user from the runtime user.**

## Encryption, logging and network reach
<!-- bite: 8ae0c915-b591-412c-be31-2b2f7d105748 -->

TLS in transit, encryption at rest, and two habits people skip: never log queries carrying secrets, and keep the database off the public network entirely.

**Encryption in transit** — TLS, and verify the certificate.

**Encryption at rest** — disk-level, or column-level for specific sensitive fields.

**Don't log queries containing secrets.** Slow-query logs capture parameter values.

**Audit access to sensitive tables**, and separate production credentials from everything else.

**Restrict network access.** A database reachable from the internet will be found — Shodan scans for exposed Postgres, MongoDB and Redis continuously, and unauthenticated instances are compromised within hours.

## Choosing a database
<!-- bite: 4f07e07d-5125-4c3b-a840-480ee1d50f09 -->

**The decision framework**, compressed:

**Start with Postgres.** It is the correct default for the large majority of applications: mature, extremely capable, well-documented, permissively licensed, and it has absorbed most specialised use cases (JSONB, full-text, geospatial, time series). **Running one database well beats running four badly.**

## Choosing otherwise, for measured reasons
<!-- bite: 4e2aaf89-7035-4d15-92ea-171667cefa71 -->

Start with Postgres. The table below is the short list of measured reasons to reach for something else — a need named first, a system second.

**Choose otherwise for a specific, measured reason:**

| Reason | Consider |
|---|---|
| Sub-millisecond reads on hot data | **Redis** |
| Write throughput beyond one node, known partition key | **Cassandra / ScyllaDB** |
| Real full-text relevance ranking | **Elasticsearch** |
| Analytical scans over hundreds of millions of rows | **ClickHouse / DuckDB** |
| Unbounded-depth graph traversals as the primary query | **Neo4j** |
| Horizontal scale *with* SQL and transactions | **CockroachDB / TiDB / Vitess** |
| Document model genuinely fits, flexible schema | **MongoDB** |

## Questions to ask before adopting anything
<!-- bite: 33c4d9e7-52ae-4964-943f-9c1683f1c0f2 -->

Access patterns, volume and growth, consistency needs, who operates it at 3 a.m., and the migration path off it. If the access patterns are unknown, that itself argues for relational.

**Full tours of each engine are in the [[databases/engines/index|engine subjects]], and choosing between them by access pattern is [[databases/40-nosql-models-1|NoSQL Models]].**

**Questions to ask before adopting anything:**

- **What are the access patterns?** If you don't know, that argues for relational
- **What's the actual data volume and growth rate?** Measured, not imagined
- **What consistency do you need?** Where can you tolerate staleness?
- **Who operates it at 3am?** A database nobody on the team knows is a liability
- **What's the migration path off it** if it's wrong?

## Decisions made for scale that never arrived
<!-- bite: 34ff28b1-3512-45db-86fa-7753d5de4870 -->

The questions above (access patterns, volume, consistency, who operates it at 3 a.m., the way off) exist to prevent the most expensive outcome: paying daily complexity for hypothetical scale.

> **The most expensive database decisions are the ones made for anticipated scale that never arrived.** Systems are far more often over-engineered for scale than under-engineered — and the cost is paid daily, in complexity, while the benefit stays hypothetical.

## Practical notes
<!-- bite: c8988d6d-4d20-431a-b8fa-fdcd1e314b4e -->

**Read `pg_stat_statements` weekly.** It tells you where the time goes, and the answer is usually surprising.

**Set `statement_timeout` and `idle_in_transaction_session_timeout`.** Two settings that prevent a large class of incidents.

**`lock_timeout` before every migration.**

**Test restores, not just backups.** → [[databases/29-durability-and-recovery-1|Backups]]

**Keep a production-sized staging copy** (anonymised) for testing migrations and plans. **Plan behaviour at 10 million rows cannot be inferred from 10,000.**

**Version-control everything** — schema, migrations, configuration, and the extensions you rely on.

**Know your defaults.** Isolation level, `random_page_cost`, `work_mem`, connection limits. **Several are wrong for modern hardware.**

---

## Common pitfalls
<!-- bite: b6aae1ef-32ce-40ad-81dc-63147c510745 -->

1. **Migrations without `lock_timeout`.** One slow query plus one `ALTER TABLE` queues every new query behind the waiting migration — worked example 2's timeline.
2. **Contracting in the same deploy.** Dropping the old column while old app versions still run breaks them mid-rollout; contract in a later release.

## Common pitfalls continued: queries and monitoring
<!-- bite: 17cfc48a-d4cd-4881-a58a-7655328567e2 -->

3. **Shipping N+1 unnoticed.** A page of 50 rows making 51 queries looks fine in development and melts in production; assert query counts in tests.
4. **Sorting `pg_stat_statements` by mean time.** The 3 ms query called 100,000 times a day outranks the 500 ms rarity — rank by total time.
5. **String-concatenated SQL.** An f-string pasting user input into SQL is injection, whatever the ORM usually does for you; parameterise, always.
6. **Backups nobody has restored.** A restore's real duration is your recovery-time evidence; an untested backup is a hypothesis.

## Limits: operating advice is engine-shaped
<!-- bite: 4de37394-fb4a-49ee-9cd3-b3ba64916880 -->

- **The price list is PostgreSQL's.** Other engines locker differently (MySQL's online DDL and gh-ost exist because its locks differ); the expand–contract shape travels, the table does not.
- **Batch arithmetic assumes steady batches.** Real backfills contend with traffic, so elapsed time on a busy system exceeds the clean multiplication.
- **Total-time ranking needs volume.** `pg_stat_statements` ranks last window's shapes; a release that changed traffic rewrites the ranking.
- **Monitoring warns, it does not fix.** Every signal named here needs an owner and a runbook, or it is a dashboard nobody reads at 3 a.m.

## Check your understanding
<!-- bite: ce845852-4040-42a2-9ae2-f1ff1ad8a9cb -->

Try each one before you open the answer.

1. <!-- q: mcq id="231600e8" -->
   Which line of application code is open to SQL injection?

   - [ ] `cur.execute("SELECT * FROM users WHERE email = %s", (email,))`
   - [x] `cur.execute(f"SELECT * FROM users WHERE email = '{email}'")`
   - [ ] `User.objects.filter(email=email)`
   - [ ] A prepared statement with a bound parameter

   <details><summary>Answer</summary>

   The f-string. It pastes the user's text straight into the SQL, so `' OR '1'='1` changes the query. Parameterised queries and ORMs send the value separately, so it can never become SQL.

   </details>

## Before moving on
<!-- bite: 9647ad6c-b48c-4621-bcd7-be843df95501 -->

You can count an N+1 page and a backfill's batches, rank queries by total time, and walk the lock queue a careless migration creates.

**Next:** [[databases/38-practice-exercises|Practice Exercises]]. You've read the whole course; now break a real database on purpose, with a big table, and watch each idea from the course happen.

## Related
<!-- bite: 3f33d097-7878-44c1-9845-88caafee767d -->

- Previous: [[databases/36-operating-a-database-2|36 — Operating a Database 2: ORMs, N+1 and Monitoring]] — the N+1 problem and other ORM traps, and monitoring connections, bloat and slow queries.

- [[databases/32-replication-and-scaling-1|Replication and Scaling]] — when one machine isn't enough
- [[databases/interview/01-sql-modelling-and-internals|Databases interview]] — what gets asked about all this
- [[devops/07-observability/index|Observability]] — the monitoring layer
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: af818949-e62a-4f4c-a86f-e77a998b04ae -->

**Level:** Intermediate → Advanced. **Covers:** Least privilege, encryption and network reach, and choosing a database for measured reasons.
