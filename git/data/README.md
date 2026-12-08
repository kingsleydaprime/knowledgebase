---
lesson: false
---

# Git practice data: scenario scripts

The git course is practised in your own repository, `~/git-practice/mama-put-menu`, which you build from lesson 01. Some situations are slow or awkward to set up by hand: a conflict, a branch with fifteen messy commits, thirty commits with one hidden bug, a team to force-push over. Each script below builds one of those in a new folder, so you can break it, fix it, delete it and make it again.

Download a script into `~/git-practice` and run it with `bash`, for example:

```bash
cd ~/git-practice
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-conflict.sh
bash make-conflict.sh
```

Each script refuses to overwrite a folder that already exists, and sets its own author name, so it works before you've configured Git.

| Script | What it makes | First used in |
|---|---|---|
| [make-conflict.sh](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-conflict.sh) | `conflict-practice/`: `main` and `price-rise` both changed the jollof rice price, so merging them conflicts | [[git/05-merging\|05 Merging]] |
| [make-messy-branch.sh](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-messy-branch.sh) | `messy-branch/`: `weekend-specials` has 15 commits like "wip" and "oops" adding four specials; `main` has moved on by one commit | [[git/06-rebasing\|06 Rebasing]] |
| [make-bisect.sh](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-bisect.sh) | `bisect-practice/`: 30 commits to a price list; one writes zobo's price as `6OO` (letter O), and `check-prices.sh` in every commit catches it | [[git/09-investigating-history\|09 Investigating History]] |
| [make-drill.sh](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-drill.sh) | `drill/`: a shared `remote.git` and two clones, `you/` and `ada/`, for the disaster drill | [[git/10-undoing-things\|10 Undoing Things]] |

**Not run yet:** these scripts were written and syntax-checked (`bash -n`) but haven't been run. Listed in labs/README.md, "Labs not run yet".
