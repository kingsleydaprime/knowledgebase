#!/usr/bin/env bash
# make-bisect.sh: makes a practice repo with 30 commits to a price list. One of
# them quietly breaks a price, and check-prices.sh (in every commit) catches it.
# The first commit is tagged `opening-day`, and it was fine. Find the bad commit
# with git bisect.
#
#   bash make-bisect.sh              # makes ./bisect-practice
#
# Used in git/09-investigating-history.
set -euo pipefail
dir="${1:-bisect-practice}"
if [ -e "$dir" ]; then echo "$dir already exists: delete it or pass another name"; exit 1; fi

export GIT_AUTHOR_NAME="Mama Put" GIT_AUTHOR_EMAIL="mama@example.com"
export GIT_COMMITTER_NAME="Mama Put" GIT_COMMITTER_EMAIL="mama@example.com"

git init -q -b main "$dir"
cd "$dir"

cat > check-prices.sh <<'CHECK'
#!/usr/bin/env bash
# check-prices.sh: every price in prices.csv must be a whole number above 0.
status=0
while IFS=, read -r item price; do
  if ! [[ "$price" =~ ^[1-9][0-9]*$ ]]; then
    echo "bad price for $item: '$price'"
    status=1
  fi
done < <(tail -n +2 prices.csv)
if [ "$status" -eq 0 ]; then echo "all prices ok"; fi
exit "$status"
CHECK
chmod +x check-prices.sh

items=("jollof rice" "fried rice" "ofada rice" "beans" "plantain" "moi moi" "pepper soup" "suya" "zobo" "chapman")
prices=(1500 1500 2000 800 500 600 3000 1000 600 800)
zobo=8

write_prices() {
  { echo "item,price"
    for i in "${!items[@]}"; do echo "${items[$i]},${prices[$i]}"; done
  } > prices.csv
}

commit_on_day() {  # day, message
  local when; when=$(printf '2026-01-%02d 12:00:00 +0100' "$1")
  GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git commit -q -am "$2"
}

write_prices
git add check-prices.sh prices.csv
when='2026-01-01 12:00:00 +0100'
GIT_AUTHOR_DATE="$when" GIT_COMMITTER_DATE="$when" git commit -q -m "Opening day price list"
git tag opening-day

for day in $(seq 2 30); do
  if [ "$day" -eq 19 ]; then
    prices[$zobo]="6OO"            # the letter O, twice: looks like 600, isn't
    write_prices
    commit_on_day "$day" "Update zobo price"
    continue
  fi
  i=$(( (day * 7) % ${#items[@]} ))
  if [ "$i" -eq "$zobo" ]; then i=$(( (i + 1) % ${#items[@]} )); fi
  prices[$i]=$(( prices[$i] + 50 ))
  write_prices
  commit_on_day "$day" "Raise ${items[$i]} to ${prices[$i]}"
done

echo "Made $dir with $(git rev-list --count HEAD) commits. Now run:  cd $dir && ./check-prices.sh"
