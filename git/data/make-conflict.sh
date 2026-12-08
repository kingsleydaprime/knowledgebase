#!/usr/bin/env bash
# make-conflict.sh: makes a practice repo where `main` and `price-rise` both
# changed the jollof rice price. Merge price-rise into main to get the conflict.
#
#   bash make-conflict.sh            # makes ./conflict-practice
#   bash make-conflict.sh try-again  # makes ./try-again
#
# Used in git/05-merging. Safe to run as often as you like: it only makes a new folder.
set -euo pipefail
dir="${1:-conflict-practice}"
if [ -e "$dir" ]; then echo "$dir already exists: delete it or pass another name"; exit 1; fi

export GIT_AUTHOR_NAME="Mama Put" GIT_AUTHOR_EMAIL="mama@example.com"
export GIT_COMMITTER_NAME="Mama Put" GIT_COMMITTER_EMAIL="mama@example.com"

git init -q -b main "$dir"
cd "$dir"

write_prices() {  # jollof, plantain
  printf 'item,price\njollof rice,%s\nfried rice,1500\nofada rice,2000\nbeans,800\nplantain,%s\n' "$1" "$2" > prices.csv
}

write_prices 1500 500
git add prices.csv
git commit -q -m "Add the price list"

git switch -q -c price-rise
write_prices 1800 500
git commit -q -am "Raise jollof rice to 1800 (rice went up)"

git switch -q main
write_prices 1600 600
git commit -q -am "Jollof rice 1600, plantain 600 (new market prices)"

echo "Made $dir. Now run:  cd $dir && git merge price-rise"
