---
id: 9b546bf4-df7f-4a99-95ed-40ac91e280d8
---

# Cleaning Up a Linux System

**Most of the space on a full computer is taken by files nobody chose to keep.**

## Before you start
<!-- bite: 206c57fc-2fcf-48e2-a207-9eaa3c0ff7bd -->

You should be able to:

- move around folders in a terminal ([[devops/01-linux/02-navigating-file-system|Navigating the Filesystem]]);
- install and remove a program ([[devops/01-linux/05-package-management|Package Management]]).

After this lesson you will be able to:

- find what is filling a disk, starting from the biggest thing;
- tell a cache, a leftover and a real file apart;
- check a removal before you run it.

The commands marked Fedora use `dnf`. On Ubuntu, `apt` does the same jobs.

## What cleaning up a system is
<!-- bite: 4717170c-851b-4d60-8782-2457daff6d05 -->

So your disk is nearly full. Which files should go? Cleaning up means finding out what is using the space, deciding what you can live without, and removing it without breaking anything.

The order matters: **measure, sort, check, remove, write it down.** People get into trouble when they start at "remove".

## Think of it like this
<!-- bite: 9447c78e-cba8-4657-ac64-7d8d005cfab3 -->

Think of a kitchen store that is so full the door can't close. You could throw out the first bag you see. But maybe that is the rice!

So you look first. The big things are not the food. They are empty cartons, nylon bags from the market, and the box of a blender that spoiled two years ago. Clear those, and there is space again, and nobody goes hungry.

Where the picture stops matching: in a kitchen you can see what is big. On a computer, a huge folder and an empty one look the same until you measure them. And what you delete with `rm` does not wait in a dustbin outside. It is gone.

## Measure the whole disk first
<!-- bite: 5be8b1ea-78bd-4d34-8026-86ea9a183d13 -->

Start with one question: how full is it?

```bash
df -h /
```

`df` means "disk free", and `-h` means "human", so it prints GB and not a long number of blocks. You will see something like this:

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda3       236G  184G   49G  80% /
```

This says the disk is 80% full. Write the number down, because it is how you will prove the cleaning worked. But `df` only tells you *that* the disk is full. To know *what* filled it, we need another command.

## Find the biggest folders
<!-- bite: a29e5dec-63f0-4a2e-9b71-a73a645b6548 -->

`du` means "disk usage". It adds up the size of everything in a folder:

```bash
cd ~
du -xsh .[!.]* * 2>/dev/null | sort -rh | head -20
```

Read it one piece at a time:

1. **`du -xsh`**: `-s` gives one total per item, `-h` prints human sizes, and `-x` stays on this disk, so a plugged-in drive is not counted.
2. **`.[!.]* *`**: the hidden items, then the normal ones. Hidden folders start with a dot, and they are often the biggest.
3. **`2>/dev/null`**: hides the "permission denied" messages.
4. **`sort -rh | head -20`**: biggest first, and only the top 20.

Now go into the biggest folder and run it again. Repeat until you reach something you can name. This is called **drilling down**.

`du` has to visit every file, so a big folder takes time. Measure one folder at a time, not the whole disk in one go.

## Sort what you find into four groups
<!-- bite: 36c595eb-45e7-4eac-9b96-a171683d211c -->

You now have a list of big folders. Before touching any of them, say which group each one is in:

1. **Cache**: This is a copy kept to save time. If you delete it, the program downloads or builds it again. Package managers keep big ones, and so do browsers.
2. **Build output**: This is what a tool made from your code, such as `node_modules`, `target` or `.next`. You can make it again, but it costs time and data.
3. **Leftover**: This is data from a program that is no longer installed. Removing a program usually leaves its settings behind.
4. **Real data**: These are your documents, your photos, your databases and your settings. No command can bring them back.

Clear group 1 first, because it is the biggest win for the smallest risk. Then group 3, after you look inside. Group 2 only for projects you have paused. Leave group 4 alone, or move it to another drive.

## Clear a cache with its own command
<!-- bite: c6dbb883-338d-4d90-ad68-9ed148695d6a -->

Where you can, let the program clear its own cache. It knows which files are safe:

| Program | Command |
|---|---|
| npm | `npm cache clean --force` |
| uv | `uv cache clean` |
| Yarn | `yarn cache clean` |
| dnf (Fedora) | `sudo dnf clean all` |
| apt (Ubuntu) | `sudo apt clean` |

Fedora can also keep system updates it downloaded but never installed. They can grow to many GB in `/var/lib/dnf`, and this clears them:

```bash
sudo dnf offline clean
```

Your projects will still run after this. The next install will be slower and use data, because the files have to be downloaded again. So don't clear the caches the night before you travel somewhere with bad network!

## Know where a program came from
<!-- bite: cd71b9d9-48ba-468a-b405-74f8487b7c66 -->

Now for the programs themselves. You can't remove a program properly until you know how it got there, because each way of installing has its own way of removing:

| It came from | How to check | How to remove it |
|---|---|---|
| dnf (Fedora) | `rpm -qf $(which NAME)` | `sudo dnf remove NAME` |
| Flatpak | `flatpak list --app` | `flatpak uninstall APP_ID` |
| npm | `npm ls -g` | `npm uninstall -g NAME` |
| cargo | `cargo install --list` | `cargo uninstall NAME` |
| an AppImage or a copied file | `which NAME` | delete the file and its menu entry |

Menu entries live in `~/.local/share/applications`. Each one is a small text file ending in `.desktop`.

Flatpak apps also share big support packages called **runtimes**. When the last app that needs a runtime goes, the runtime stays behind. This removes the ones nobody needs, and shows you the list first:

```bash
flatpak uninstall --unused
```

## Ask what else will go
<!-- bite: 8916bd63-5458-40fd-a559-31106c3f4241 -->

Programs lean on each other. If you remove one, everything that needs it goes too. So ask first (Fedora):

```bash
dnf remove --assumeno gcc
```

`--assumeno` answers "no" for you, so nothing is removed. It only shows the plan. This is called a **dry run**.

Before you run it, guess: `gcc` is a C compiler. What else could go with it?

<details><summary>What happened on one Fedora laptop</summary>

28 packages would go, and Go and clang were among them. On the same laptop, removing Ghostscript, a program for PDF files, would take printing away too.

</details>

On Ubuntu, the dry run is `apt remove --simulate gcc`. If you see a name you use in that list, stop.

## Look inside before you delete
<!-- bite: 3147f4cb-6b4c-476d-b1d1-26d57968262c -->

A leftover folder can hold something of yours. Look first:

```bash
du -h -d2 FOLDER | sort -rh | head
find FOLDER -type f \( -name '*.docx' -o -name '*.md' -o -name '*.pdf' \)
```

The first command shows what is big in there. The second looks for documents. In real cleanups this finds things like old backups of school documents, sitting inside the data of an office app that was about to be deleted.

## "Not used" needs proof
<!-- bite: a3f0daa9-620a-4887-8a84-243148af6c4e -->

It is easy to say "I don't use that". The dates on the files can help:

```bash
find FOLDER -type f -printf '%TY-%Tm-%Td %p\n' | sort | tail -3
```

This prints the three files that changed last. But be careful with what a date means. The date on an AI model says when it was *downloaded*, not when it was last *used*. A model can look two months old while another program uses it every week.

So for anything that runs in the background, check its log too:

```bash
journalctl -u SERVICE_NAME --since "1 month ago" | tail
```

If something is still calling it, it is in use, even if you forgot about it.

## Write down what you removed
<!-- bite: 57fb7ee6-e1ba-4c54-8a02-b08ec33be67f -->

Keep one file that lists what is installed, what it is for, and how to remove it. When something goes, move it to a "Removed" list with the date and the reason.

Three months later you will ask "where did that program go?", and the file will answer. Then run `df -h /` again and compare it with the number you wrote down at the start.

## Common pitfalls and traps
<!-- bite: 67b3de3c-3bfe-4fc0-829c-b4f83492326f -->

1. **`rm -rf` has no undo.** Read the path twice. A space in the wrong place, like `rm -rf ~/ .cache`, means "delete my whole home folder".
2. **Deleting a folder by hand when a package manager owns it.** The package manager still thinks the program is there.
3. **Removing packages because the names look strange.** Many are parts of the system itself.
4. **Treating container volumes like a cache.** Images can be downloaded again. Volumes often hold databases.
5. **Clearing a browser's cache while it is open.** Close it first.

## Check your understanding
<!-- bite: 83ed1b13-10a5-48d4-9132-39415988fd09 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f32e5f99" -->
   A laptop is 90% full. Which of these is the safest to delete first?

   - [ ] A container volume called `shop_postgres_data`
   - [x] The npm download cache
   - [ ] A folder of documents from a program you removed
   - [ ] A package called `glibc` that you don't recognise

   <details><summary>Answer</summary>

   The npm cache. npm downloads it again when it needs it. The volume probably holds a database, the documents may be your only copy, and `glibc` is part of the system.

   </details>

2. <!-- q: exact id="bc9b0770" answer="--assumeno" accept="assumeno" -->
   Which option makes `dnf remove` show its plan without removing anything?

   <details><summary>Answer</summary>

   `--assumeno`. It answers "no" to the question at the end, so you see the list and nothing changes.

   </details>

3. <!-- q: gap id="e91d38c3" answers="df;du" -->
   To see how full a disk is, use ___. To see which folder is big, use ___.

   <details><summary>Answer</summary>

   `df` reports on the whole disk. `du` adds up the files in a folder.

   </details>

4. <!-- q: open id="be8fcae5" -->
   A file was downloaded in October, and nobody has changed it since. Your friend says, "It's December, so nobody uses it. Delete it." What is wrong with that?

   <details><summary>Answer</summary>

   The date shows when the file last *changed*. A program can read a file every day without changing it. Check the program's log, or what its settings point to, before deciding.

   </details>

## Practice — independent task
<!-- bite: b712e26b-4066-4616-b761-fbb43d1b3fcb -->

Practise on a pretend home folder, so nothing real is at risk. This makes one:

```bash
mkdir -p /tmp/practice/.cache/tool /tmp/practice/.oldapp /tmp/practice/Documents
head -c 30M /dev/zero > /tmp/practice/.cache/tool/download.bin
head -c 12M /dev/zero > /tmp/practice/.oldapp/index.db
echo "my only copy" > /tmp/practice/.oldapp/essay.docx
echo "notes" > /tmp/practice/Documents/notes.md
```

`.oldapp` belongs to a program that is no longer installed. Your job:

1. List the folders, biggest first.
2. Write down which of the four groups each one is in.
3. Free at least 40 MB without losing anything that can't be replaced.

**Done when:** `du -sh /tmp/practice` shows less than 1 MB, and both `essay.docx` and `notes.md` still exist.

<details><summary>One way to do it</summary>

```bash
cd /tmp/practice
du -xsh .[!.]* * | sort -rh
find .oldapp -type f
mv .oldapp/essay.docx Documents/
rm -r .cache/tool .oldapp
du -sh /tmp/practice
ls Documents
```

The `find` is the important line. Without it, the essay is gone.

</details>

## Before moving on
<!-- bite: 118ee3e2-cb78-4d8a-b726-df9513f76ab5 -->

You are ready when you can say, for any big folder, which of the four groups it is in and how you know. In short: measure, sort, check, remove, write it down.

## Related
<!-- bite: 338bde1e-fa4a-4dc9-9163-6ff884a089e8 -->

- [[devops/01-linux/18-disks-and-filesystems|Disks and Filesystems]] — what to do when a disk is completely full, and how to add another
- [[devops/01-linux/17-logs-and-journald|Logs and journald]] — reading logs, and stopping them from filling the disk
- [[devops/01-linux/09-symbolic-links|Symbolic Links]] — useful after you move a big folder to another drive

## About this lesson
<!-- bite: f34171d2-a5c6-4598-852e-d7aa8060f5b2 -->

**Level:** Beginner to intermediate. **Covers:** freeing space on a Linux computer and removing programs safely. **Sources:** a real cleanup of a Fedora 44 laptop in December 2026.
