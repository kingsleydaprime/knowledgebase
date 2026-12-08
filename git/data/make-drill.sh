#!/usr/bin/env bash
# make-drill.sh: sets up the disaster drill. Makes a folder holding a shared
# "remote" and two laptops that cloned it, `you` and `ada`, so you can break
# things (including a force-push over Ada's work) without touching a real repo.
#
#   bash make-drill.sh               # makes ./drill
#
#   drill/
#   ├── remote.git   the shared repository (what GitHub would hold)
#   ├── you/         your laptop: main, plus a local branch add-drinks
#   └── ada/         Ada's laptop
#
# Used in git/10-undoing-things.
set -euo pipefail
dir="${1:-drill}"
if [ -e "$dir" ]; then echo "$dir already exists: delete it or pass another name"; exit 1; fi

mkdir -p "$dir"
cd "$dir"
root=$(pwd)

git init -q --bare -b main remote.git
git clone -q remote.git you 2>/dev/null
git clone -q remote.git ada 2>/dev/null
git -C you config user.name "You";  git -C you config user.email "you@example.com"
git -C ada config user.name "Ada";  git -C ada config user.email "ada@example.com"

cd "$root/you"
printf '# Mama Put menu\n\n- Jollof rice\n' > menu.md
printf 'item,price\njollof rice,1500\n' > prices.csv
git add menu.md prices.csv
git commit -q -m "Add menu and prices"
printf -- '- Fried rice\n' >> menu.md;  printf 'fried rice,1500\n' >> prices.csv
git commit -q -am "Add fried rice"
printf -- '- Plantain\n' >> menu.md;    printf 'plantain,500\n' >> prices.csv
git commit -q -am "Add plantain"
printf -- '- Beans\n' >> menu.md;       printf 'beans,800\n' >> prices.csv
git commit -q -am "Add beans"
git push -q -u origin main 2>/dev/null

git switch -q -c add-drinks
printf -- '- Zobo\n' >> menu.md;        printf 'zobo,300\n' >> prices.csv
git commit -q -am "Add zobo"
printf -- '- Chapman\n' >> menu.md;     printf 'chapman,800\n' >> prices.csv
git commit -q -am "Add chapman"
git switch -q main

git -C "$root/ada" pull -q 2>/dev/null

echo "Made $dir. You are 'you'; Ada is 'ada'. Start with:  cd $dir/you && git log --oneline --graph --all"
