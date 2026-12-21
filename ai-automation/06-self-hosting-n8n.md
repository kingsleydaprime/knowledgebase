---
id: 11fb2aa1-4323-45f3-af1d-b5b45d4df798
---

# Self-Hosting n8n

**Self-hosting n8n means running the n8n automation tool on your own server instead of using the paid cloud version.**

## What self-hosting n8n is
<!-- bite: 4af29831-3bfe-49c3-916b-78c74873da07 -->

Why run it yourself? Mostly to keep your data, such as emails and passwords for other services, on a machine you control. That comes with a price: the server, its database, its backups and its upgrades are now yours to look after.

## Why self-host
<!-- bite: dab082a0-4b55-4fb7-a2b5-35018afd6bbd -->

**Data residency** is the real reason. A workflow reading your email, touching your CRM and holding credentials for twenty services is a high-value target and a compliance question. Self-hosting means that data never leaves infrastructure you control → [[cybersecurity/08-governance-risk-and-compliance/index|GRC]].

Secondary: cost at volume (cloud plans price per execution), no execution limits, and network access to internal systems a hosted service cannot reach.

**Against it, honestly:** you now operate a stateful service with a database, backups, upgrades, TLS and monitoring. **That is a real, ongoing cost**, and for a small team the cloud plan is frequently the better trade → [[systems-engineering/08-trade-studies|trade studies]].

## The licence, stated plainly
<!-- bite: 1051e5b8-0ba3-4945-981d-c9757530927e -->

n8n is **fair-code**, under the Sustainable Use Licence — **not open source** by the OSI definition. You may self-host freely for internal business use and modify it. You may **not** sell it as a service or offer it as a hosted product to others. Some enterprise features (SSO, the Git integration, log streaming) are separately licensed.

**For internal automation this is a non-issue. If you intended to resell it, read the licence properly** — that's exactly the sort of constraint a trade study should surface before the build, not after.

## The minimum real deployment
<!-- bite: 9c44edce-e2a5-45b7-9db3-c47105154e60 -->

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: n8n
      POSTGRES_USER: n8n
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes: [pgdata:/var/lib/postgresql/data]

  n8n:
    image: docker.n8n.io/n8nio/n8n
    restart: unless-stopped
    environment:
      DB_TYPE: postgresdb
      DB_POSTGRESDB_HOST: postgres
      DB_POSTGRESDB_PASSWORD: ${DB_PASSWORD}
      N8N_ENCRYPTION_KEY: ${ENCRYPTION_KEY}
      N8N_HOST: n8n.example.com
      WEBHOOK_URL: https://n8n.example.com/
      N8N_PROTOCOL: https
      EXECUTIONS_DATA_PRUNE: "true"
      EXECUTIONS_DATA_MAX_AGE: "336"        # hours (14 days)
    volumes: [n8n_data:/home/node/.n8n]
    depends_on: [postgres]

volumes: { pgdata: {}, n8n_data: {} }
```

Behind a reverse proxy terminating TLS → [[devops/02-networking-and-web/index|networking and web]].

**Five things in there that are load-bearing:**

**1. Use PostgreSQL, not the default SQLite.** SQLite is the default and is fine for evaluation only — it degrades badly with concurrent executions and makes backups awkward → [[databases/index|databases]].

**2. `N8N_ENCRYPTION_KEY` is the whole security model.** Every stored credential is encrypted with it. **Set it explicitly, back it up separately from the database, and never rotate it casually** — lose it and every credential must be re-entered by hand. A backup of the database *without* this key is useless.

**3. `WEBHOOK_URL` must be the public URL.** Behind a proxy, n8n doesn't know its own external address and will hand out webhook URLs pointing at `localhost` — a confusing failure that looks like a networking problem.

**4. Prune execution data.** Every run stores its full payload at every node. **Unpruned, this grows until the disk fills**, and it's the single most common self-hosting incident.

**5. `restart: unless-stopped`**, because the process will die eventually.

## Scaling, when you get there
<!-- bite: 9be0240e-7b5f-4291-bf87-9f453142c8cb -->

The default is one process doing everything. Past a few hundred executions an hour:

**Queue mode** — a main process handling the UI and webhooks, Redis as the queue, and **N worker containers** executing workflows. Horizontal, and the standard answer.

**The scaling limits worth knowing:**
- **Long-running workflows hold a worker** for their duration. A few slow ones can starve everything else — chunk them, or split into triggered stages
- **Concurrency is bounded by workers, not by CPU**
- **The database becomes the bottleneck** before the workers do, largely because of execution-data writes — which is another reason pruning matters

## Operating it
<!-- bite: 0aafec68-7073-4bde-93e2-2a1894b7d8fd -->

**Backups:** the Postgres database **and** the encryption key, tested by actually restoring → [[databases/35-operating-a-database-1|operating a database]].

**Upgrades:** pin a version tag rather than `latest`, read the release notes for breaking node changes, and **test on a copy first.** Workflows can break on upgrade when a node's behaviour changes.

**Version control:** export workflows to JSON and commit them, or use the paid Git integration. **Without this, your automations exist only in a database** with no history and no review → [[git/index|git]].

**Access control:** the free tier's user management is basic. **Anyone who can edit a workflow can use every stored credential** — they can't read the secret, but they can make it call anything. Treat editor access as credential access, and keep the instance off the public internet if you can, or behind SSO.

**Monitoring:** health endpoint, plus the absence-alerting from [[ai-automation/05-error-handling-and-retries|note 05]]. **A monitoring system that only watches the container is watching the wrong thing** — the container stays up while every workflow silently fails.

## When not to self-host
<!-- bite: 916d3f55-4cd9-4464-afba-2e6310552973 -->

**Be honest about this**, because the enthusiasm for self-hosting frequently outruns the appetite for operating it:

- **A small team with no one on call.** n8n Cloud costs less than the hours
- **Automations that are business-critical from day one** — start managed, move when you have the operational muscle
- **No existing Docker/Postgres competence.** This is a poor first stateful service to learn on → [[devops/04-vps/vps-setup|VPS setup]] is the better starting point

**The pattern that works: start on cloud, self-host once you know what your workflows actually are.** Migration is an export and an import; premature self-hosting is weeks of yak-shaving before you've validated the automation is even useful.

## Related
<!-- bite: 05f5bf98-e62f-4b71-96e8-930013d32f68 -->
- [[ai-automation/05-error-handling-and-retries|error handling and retries]]
- [[devops/03-docker/index|Docker]] · [[devops/04-vps/vps-setup|VPS setup]]
- [[devops/06-secret-management/index|secret management]] — the encryption-key argument
- [[databases/35-operating-a-database-1|operating a database]]

## About this lesson
<!-- bite: f18ac7da-97e8-45d3-8cc1-ecc138e2466c -->

**Level:** Intermediate. **Covers:** Docker, the database, the encryption key — and an honest account of when hosting it yourself is the wrong call.

*Source: [reference] — from the n8n self-hosting documentation, Aug 2026.*
