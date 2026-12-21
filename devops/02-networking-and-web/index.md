# Networking & Web Servers

**Networking and web servers are the protocols every service talks over (DNS, HTTP/S, TLS, SSH) and the programs that sit in front of an application to receive its traffic (Nginx, reverse proxies, load balancers, caches).**

This is the *operational* view: running and debugging network services. The theory of the OSI model and TCP lives in [[networking/index|Networking]].

## What you'll be able to do

By the end of this section you will be able to:

- explain what DNS, HTTP/HTTPS, TLS and SSH each do, and which ports they use;
- set up Nginx as a reverse proxy and load balancer in front of an app;
- tell a forward proxy from a reverse proxy;
- expose a local app over public HTTPS with a tunnel, for OAuth callbacks and webhooks.

## Reading order

1. [[devops/02-networking-and-web/01-networking-and-protocols|01 — Networking & Protocols]] — the OSI model, TCP/UDP, DNS, HTTP/HTTPS, SSL/TLS, SSH, ports, and the email protocols (SMTP/IMAP/POP3, SPF/DKIM/DMARC)
2. [[devops/02-networking-and-web/02-web-servers-and-proxies|02 — Web Servers & Proxies]] — Nginx in depth, Apache/Caddy, forward vs reverse proxy, load balancing, and caching servers
3. [[devops/02-networking-and-web/03-local-https-tunnels|03 — Local HTTPS Tunnels]] — exposing localhost over public HTTPS for OAuth callbacks and webhooks; cloudflared vs ngrok, named vs quick tunnels

## Related
- [[devops/01-linux/13-network-fundamentals|Linux networking fundamentals]] — the host-level view
- [[devops/01-linux/14-basic-ssh-config|SSH config]] — SSH in practice
- [[devops/06-secret-management/index|Secret Management]] — TLS certificates are secrets
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** intermediate.
