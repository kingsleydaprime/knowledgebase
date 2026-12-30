# Linux

**Linux is the operating system most servers run; working with it means using the command line to manage files, users, programs and services.**

Every other DevOps topic (Docker, cloud, deploying to a server, and the RHCSA certification track) assumes this as background.

## What you'll be able to do

By the end of this section you will be able to:

- move around the file system and work with files and text from the terminal;
- manage users, groups, permissions and packages;
- inspect and control processes, run programs as systemd services, and write your own service unit;
- schedule jobs with cron and automate work with Bash scripts;
- read logs with journalctl, manage disks and filesystems, and recover from a bad boot;
- log in over SSH and harden a public server with a firewall.

## Reading order

1. [[01-file-system|01 — The Linux Filesystem]] — "everything is a file," the directory tree, how Linux represents devices/processes/sockets
2. [[02-navigating-file-system|02 — Navigating the Filesystem]] — the commands you'll use every single day, hands-on
3. [[03-file-operations|03 — File Operations & Text Manipulation]] — creating, editing, and manipulating files/text from the terminal
4. [[04-users-and-groups|04 — Users & Groups]] — Linux as a multi-user system from day one, and how permissions/ownership follow from that
5. [[05-package-management|05 — Package Management]] — installing software via a package manager instead of a downloaded installer
6. [[06-process-management|06 — Process Management]] — every running program is a process; inspecting and controlling them
7. [[07-systemd-and-services|07 — systemd & Services]] — how background programs (nginx, postgres, ssh) are managed as services
8. [[08-writing-a-system-d-service|08 — Writing a systemd Service]] — writing your own service unit file (companion note to the one above)
9. [[09-symbolic-links|09 — Symbolic Links]] — pointers to another file/directory, and how they differ from a hard link
10. [[10-environment-variables|10 — Environment Variables]] — variables available system-wide to any process
11. [[11-cron-jobs|11 — Cron Jobs]] — scheduling commands to run automatically
12. [[12-bash-scripting|12 — Shell Scripting]] — automating the commands above into reusable scripts, plus `set -euo pipefail`, heredocs (**and the delimiter-collision trap**), and **flag conventions for scripts that touch production data**
13. [[17-logs-and-journald|17 — Logs and journald]] — reading the machine's own account of what happened: `journalctl`, where each distro keeps its log files, making the journal survive a reboot, and stopping logs filling the disk
14. [[16-sed-and-awk|16 — sed and awk]] — transforming text rather than just finding it: line-range extraction, substitution, and column/aggregate processing
15. [[18-disks-and-filesystems|18 — Disks and Filesystems]] — partition → format → mount, `fstab` by UUID, the full-disk emergency (`df -i`, `lsof +L1`), and LVM for storage you can grow
16. [[19-the-boot-process|19 — The Boot Process]] — firmware → GRUB → kernel → systemd, which handoff each symptom points at, and getting into rescue mode when a bad `fstab` line stops the boot
17. [[21-cleaning-up-a-linux-system|21 — Cleaning Up a Linux System]] — finding what fills a disk, telling a cache from real data, and checking a removal before you run it
18. [[13-network-fundamentals|13 — Networking Fundamentals]] — the networking concepts you need before SSH makes sense
19. [[14-basic-ssh-config|14 — SSH — Secure Shell]] — remotely controlling another machine over an encrypted session — how you'll access every server/cloud instance you ever deploy to
20. [[20-firewalls-and-hardening|20 — Firewalls and Hardening]] — `ss -tulpn` before any rule, ufw and firewalld, keys-only SSH, AppArmor vs SELinux, and the ten-minute baseline for any public box

> **On the numbering:** the list above is the reading order. The numbers in the link names are the lessons' file numbers, so from lesson 13 on they do not match the list position.

## Next layer — RHCSA certification track

[[devops/01-linux/15-rhcsa/index|15 — Red Hat Certified System Administrator (RHCSA) V10]] — a structured cert-prep course built on top of everything above, going deeper on RHEL specifics (SELinux contexts, firewalld zones and rich rules, Podman, Stratis, image mode).

Logs, storage, boot and firewalls are covered twice: the lessons above are the Ubuntu/Debian-first core everyone needs whatever the distro, and the RHCSA lessons are the deeper RHEL versions. Each lesson above hands off to its RHCSA partner.

## Also in this section

- [[linux-reference|Linux — Comprehensive Reference Guide]] — a comprehensive standalone reference guide, meant for lookup rather than linear reading
- [[redis-fixing|Fixing redis]] — an incident write-up from a real debugging session
- `sysinfo.sh` — a script that prints a summary of the machine

## Related
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** beginner to intermediate. Lessons 01–05, 09 and 10 are beginner; the rest are intermediate.
- **Sources:** real use, from Linux certification study and real server deployments.
