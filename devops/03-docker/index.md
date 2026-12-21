# Docker

**Docker packages an app with everything it needs into a container, so it runs the same on your laptop and on a server.**

## What you'll be able to do

By the end of this section you will be able to:

- explain what a container is and why Docker exists;
- connect containers to each other and to the outside world;
- keep data safe across container restarts with volumes;
- build lean images with multi-stage builds.

## Reading order

1. [[01-new-docker|01 — Docker — The Big Picture]] — Docker, the big picture: what it is and why it exists, before any commands
2. [[02-docker-networking|02 — Docker Networking]] — containers are isolated by default; how to let them talk to each other and the outside world
3. [[03-docker-volumes|03 — Docker Volumes]] — containers are ephemeral; volumes store data outside the container lifecycle
4. [[04-multi-stage-builds|04 — Multi-Stage Builds]] — keeping the final image lean by not shipping build-time tooling

## Related
- [[devops/index|DevOps]] — the whole subject
- [[devops/01-linux/index|Linux]] — the operating system containers run on

## About this section

- **Level:** beginner to advanced. What Docker is is beginner, networking and volumes intermediate, multi-stage builds advanced.
- **Sources:** real use, from deploying apps in containers.
