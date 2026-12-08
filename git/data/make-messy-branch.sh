#!/usr/bin/env bash
# make-messy-branch.sh: makes a practice repo whose `weekend-specials` branch has
# 15 messy commits ("wip", "oops", "fix typo") adding four weekend specials,
# while `main` has moved on by one commit. Your job: rebase it onto main and
# squash it into 4 clean commits, one per special.
#
#   bash make-messy-branch.sh            # makes ./messy-branch
#
# Used in git/06-rebasing.
set -euo pipefail
dir="${1:-messy-branch}"
if [ -e "$dir" ]; then echo "$dir already exists: delete it or pass another name"; exit 1; fi

export GIT_AUTHOR_NAME="Mama Put" GIT_AUTHOR_EMAIL="mama@example.com"
export GIT_COMMITTER_NAME="Mama Put" GIT_COMMITTER_EMAIL="mama@example.com"

git init -q -b main "$dir"
cd "$dir"

printf '# Mama Put\n\nRice, swallow and soups, every day.\n' > README.md
git add README.md
git commit -q -m "Add README"

git switch -q -c weekend-specials

# Each call rewrites specials.md with the lines given, then commits.
step() {
  local msg="$1"; shift
  { printf '# Weekend specials\n\n'; printf '%s\n' "$@"; } > specials.md
  git add specials.md
  git commit -q -m "$msg"
}

A1="- Asun (spicy goat meet)"
A2="- Asun (spicy goat meat)"
A3="- Asun (spicy goat meat): 2500 naira"
P1="- Pepper soup"
P2="- Pepper soup (catfish)"
P3="- Pepper soup (catfish): 3000 naira"
O1="- Ofada rice"
O2="- Ofada rice with ayamase stew"
O3="- Ofada rice with ayamase stew: 2000 naira"
O4="- Ofada rice with ayamase stew: 2200 naira"
S1="- Small chops"
S2="- Small chops (puff-puff, samosa, spring roll)"
S3="- Small chops (puff-puff, samosa, spring roll): 1500 naira"
S4="- Small chops (puff-puff, samosa, spring roll): 1500 naira per pack"

step "wip"                 "$A1"
step "fix typo"            "$A2"
step "price"               "$A3"
step "wip"                 "$A3" "$P1"
step "more"                "$A3" "$P2"
step "add price"           "$A3" "$P3"
step "wip"                 "$A3" "$P3" "$O1"
step "stuff"               "$A3" "$P3" "$O2"
step "price ofada"         "$A3" "$P3" "$O3"
step "oops wrong price"    "$A3" "$P3" "$O4"
step "wip"                 "$A3" "$P3" "$O4" "$S1"
step "wip"                 "$A3" "$P3" "$O4" "$S2"
step "price"               "$A3" "$P3" "$O4" "$S3"
step "per pack"            "$A3" "$P3" "$O4" "$S4"
step "done i think"        "$A3" "$P3" "$O4" "$S4" "" "Served Saturday and Sunday only."

git switch -q main
printf '# Mama Put\n\nRice, swallow and soups, every day.\n\nOpen 10am to 8pm.\n' > README.md
git commit -q -am "Add opening hours"

echo "Made $dir. Now run:  cd $dir && git log --oneline --graph --all"
