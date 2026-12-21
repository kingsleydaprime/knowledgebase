# Red Hat Certified System Administrator (RHCSA) V10

**The RHCSA is Red Hat's hands-on exam for administering Red Hat Enterprise Linux (RHEL); this track prepares for version 10.**

The list below follows the course's own sections. Where a topic is already taught in the [[devops/01-linux/index|Linux]] lessons, the section links there instead of repeating it; RHEL-specific differences are added inline in those lessons.

## What you'll be able to do

By the end of this track you will be able to:

- install RHEL and work from its command line, including getting help with man pages and RHEL Lightspeed;
- manage users, permissions, processes, services, logs and scheduled tasks the RHEL way;
- configure SELinux, firewalld and network interfaces with nmcli;
- manage basic and advanced storage (LVM, Stratis, NFS and automount) and recover a system that will not boot;
- run and build containers with Podman, and understand RHEL image mode;
- pass the exam's performance-based tasks on a real VM with your notes closed.

---

## Sections

1. Training Material & PDFs — course logistics
2. Introduction to Course — course logistics
3. [[01-getting-started-with-rhel|01 — Getting Started with Red Hat Enterprise Linux]]
4. [[02-installing-rhel|02 — Installing Red Hat Enterprise Linux]]
5. [[03-accessing-the-command-line|03 — Accessing the Command Line]]
6. Manage files from the Command Line → [[devops/01-linux/02-navigating-file-system|Navigating the Filesystem]], [[devops/01-linux/03-file-operations|File Operations & Text Manipulation]]
7. [[04-get-help-in-rhel|04 — Get Help in Red Hat Enterprise Linux]]
8. Create, View & Edit Text Files → [[devops/01-linux/03-file-operations|File Operations & Text Manipulation]]
9. Manage Local Users & Groups → [[devops/01-linux/04-users-and-groups|Users & Groups]]
10. Control Access to Files → [[devops/01-linux/02-navigating-file-system|Navigating the Filesystem]] (permissions, chmod, chown)
11. Monitor & Manage Linux Processes → [[devops/01-linux/06-process-management|Process Management]]
12. Control Services & Daemons → [[devops/01-linux/07-systemd-and-services|systemd & Services]], [[devops/01-linux/08-writing-a-system-d-service|Writing a systemd Service]]
13. Configure & Secure SSH → [[devops/01-linux/14-basic-ssh-config|Basic SSH Config]], hardening in [[12-manage-network-security|12 — Manage Network Security]]
14. [[05-analyze-and-store-logs|05 — Analyze & Store Logs]]
15. Manage Networking → [[devops/01-linux/13-network-fundamentals|Networking Fundamentals]] (concepts + ufw, now with an nmcli/NetworkManager addendum for the RHEL-native side)
16. Archive and Transfer Files → [[18-archiving-and-transferring-files|18 — Archiving and Transferring Files]] (tar/gzip/bzip2/xz, sftp/scp/rsync)
17. Install & Update Software → [[devops/01-linux/05-package-management|Package Management]]
18. Access Linux File Systems → [[devops/01-linux/01-file-system|The Linux Filesystem]] *(directory tree)* + [[08-maintain-basic-storage|08 — Maintain Basic Storage]] *(mounting, fstab, filesystem types)*
19. Improving Command Line Productivity Using Shell Scripts → [[devops/01-linux/12-bash-scripting|Bash Scripting]] + [[14-text-processing-and-searching|14 — Text Processing & Searching]] (grep/find/wc/sort/cut, exam-drill depth)
20. [[06-tune-system-performance|06 — Tune System Performance]] — builds on [[devops/01-linux/06-process-management|Process Management]]
21. Schedule Future Tasks → [[devops/01-linux/11-cron-jobs|Cron Jobs]] + [[17-scheduling-user-and-system-tasks|17 — Scheduling User and System Tasks]] (at, systemd timers, systemd-tmpfiles)
22. [[07-manage-selinux-security|07 — Manage SELinux Security]]
23. [[08-maintain-basic-storage|08 — Maintain Basic Storage]]
24. [[09-maintain-advanced-storage|09 — Maintain Advanced Storage]]
25. [[10-access-network-attached-storage|10 — Access Network-Attached Storage]]
26. [[11-control-the-boot-process|11 — Control the Boot Process]]
27. [[12-manage-network-security|12 — Manage Network Security]]
28. [[13-running-containers|13 — Running Containers]]
29. Relevant Resumes — career preparation
30. Interview Content — career preparation

---

## The RHEL-specific lessons

Topics the Linux lessons do not cover, written out in full with commands, tables and exam gotchas:

- [[01-getting-started-with-rhel|01 — Getting Started with Red Hat Enterprise Linux]]
- [[02-installing-rhel|02 — Installing Red Hat Enterprise Linux]]
- [[03-accessing-the-command-line|03 — Accessing the Command Line]]
- [[04-get-help-in-rhel|04 — Get Help in Red Hat Enterprise Linux]]
- [[05-analyze-and-store-logs|05 — Analyze & Store Logs]]
- [[06-tune-system-performance|06 — Tune System Performance]]
- [[07-manage-selinux-security|07 — Manage SELinux Security]] — the biggest difference from the Ubuntu/Debian lessons
- [[08-maintain-basic-storage|08 — Maintain Basic Storage]]
- [[09-maintain-advanced-storage|09 — Maintain Advanced Storage]]
- [[10-access-network-attached-storage|10 — Access Network-Attached Storage]]
- [[11-control-the-boot-process|11 — Control the Boot Process]] — includes the full lost-root-password recovery walkthrough
- [[12-manage-network-security|12 — Manage Network Security]] — firewalld, replacing ufw
- [[13-running-containers|13 — Running Containers]] — Podman, replacing Docker
- [[14-text-processing-and-searching|14 — Text Processing & Searching]] — grep/find/wc/sort/cut/uniq, with many examples
- [[17-scheduling-user-and-system-tasks|17 — Scheduling User and System Tasks]] — `at` for one-time jobs, systemd timers + systemd-tmpfiles for system-level scheduling
- [[18-archiving-and-transferring-files|18 — Archiving and Transferring Files]] — tar/compression, sftp/scp/rsync
- [[19-flatpak|19 — Flatpak]] — sandboxed application packaging, a genuinely different model from RPM
- [[20-rhel-image-mode|20 — RHEL Image Mode (bootc)]] — bootc, RHEL 10's newest paradigm: the OS itself as an immutable, rollback-able container image

## Smaller topics folded into lessons

Three topics from the RH124/RH134 course books are short enough to live inside an existing lesson:

- **RHEL Lightspeed** (AI-assisted command-line help, new in RHEL 10) — in [[04-get-help-in-rhel|04 — Get Help in RHEL]]
- **Shell I/O redirection** (`>`, `>>`, `2>`, pipes, `tee`) — in [[03-accessing-the-command-line|03 — Accessing the Command Line]]
- **Building container images** (Containerfile, `podman build`) — in [[13-running-containers|13 — Running Containers]], alongside running pre-built images

---

## Practice

[[15-practice-exercises|15 — Practice Exercises]] — self-test tasks, goal-only (no walkthroughs), matching the exam's performance-based format. Do these on an actual VM with the notes closed, not as a reading exercise.

[[16-practice-exercises-solutions|16 — Practice Exercises: Solutions]] — worked, step-by-step answers to every task above. Check here only after attempting the task yourself — that's the entire point of the goal-only format.

## About this track

- **Level:** intermediate; it assumes the Linux lessons.
- **Sources:** the Red Hat RHCSA V10 course, and the RH124 and RH134 course books (Red Hat System Administration I and II, RHEL 10.0 editions).
- **Not covered yet:** the course's 31st section, which has not appeared in the course yet.
