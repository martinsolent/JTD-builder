#!/bin/bash
# Double-click to add a section. "new-section.command page" adds pages to an existing one.
cd "$(dirname "$0")" || exit 1

slug() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'; }
taken() { grep -rqixF -e "title: \"$1\"" -e "title: $1" index.md docs; }
valid() {
  if [[ -z $(slug "$1") || $1 == *'"'* || $1 == *\\* || $(slug "$1") == index ]]; then echo "Use a plain name without quotes."; return 1; fi
  if taken "$1"; then echo "A page called '$1' already exists."; return 1; fi
}
highest() { cat "$@" 2>/dev/null | awk '/^nav_order:/{ if ($2+0 > m) m=$2+0 } END { print m+0 }'; }

make_page() {
  cat > "docs/$folder/$2.md" <<PAGE
---
layout: default
title: "$1"
nav_order: $3
parent: "$section"
---

# $1

## What you'll do

One or two sentences on the finished result.

## Before you start

- Anything to install, sign up for or download

## Steps

### 1. First step

What to do, then what you should see.

<!-- ![Describe the screenshot](../../assets/images/$folder/$2-01.png) -->

## Check your work

- [ ] How you know it worked

## If it goes wrong

{: .note }
Common problem and how to fix it.
PAGE
}

add_to_home() {
  export ITEM="- **$section**${1:+: $1}"
  at=$(awk '/^## Tutorials/{f=1; n=NR; next} f && /^## /{f=0} f && /^[-*] /{n=NR} END{print n+0}' index.md)
  if (( at == 0 )); then printf '\n## Tutorials\n\n%s\n' "$ITEM" >> index.md; return; fi
  awk -v at="$at" '{print} NR==at { if ($0 ~ /^## /) print ""; print ENVIRON["ITEM"] }' index.md > index.tmp && cat index.tmp > index.md
  rm -f index.tmp
}

if [[ $1 == page ]]; then
  folders=(); titles=()
  for f in docs/*/index.md; do
    [[ -f $f ]] || continue
    folders+=("$(basename "$(dirname "$f")")")
    titles+=("$(sed -n 's/^title: *//p' "$f" | head -1 | tr -d '"\r')")
    echo "${#titles[@]}) ${titles[${#titles[@]}-1]}"
  done
  read -r -p "Section number: " pick
  [[ $pick =~ ^[0-9]+$ ]] && (( 10#$pick >= 1 && 10#$pick <= ${#titles[@]} )) || { echo "No such section."; exit 1; }
  folder=${folders[10#$pick-1]}
  section=${titles[10#$pick-1]}
  mkdir -p "assets/images/$folder"
  touch "assets/images/$folder/.gitkeep"
else
  read -r -p "Section name: " section
  valid "$section" || exit 1
  folder=$(slug "$section")
  [[ -e docs/$folder ]] && { echo "docs/$folder already exists."; exit 1; }
  read -r -p "Short description for the home page (optional): " about
  last=$(highest index.md docs/*/index.md)
  mkdir -p "docs/$folder" "assets/images/$folder"
  touch "assets/images/$folder/.gitkeep"
  printf -- '---\nlayout: default\ntitle: "%s"\nnav_order: %s\n---\n\n# %s\n\nWork through the pages in order.\n' \
    "$section" "$((last + 1))" "$section" > "docs/$folder/index.md"
  add_to_home "$about"
fi

n=0
if [[ $1 == page ]]; then
  n=$(for f in docs/$folder/*.md; do [[ $f == */index.md ]] || cat "$f"; done | highest -)
fi
added=0
while read -r -p "Page name (Return to finish): " name && [[ -n $name ]]; do
  valid "$name" || continue
  page=$(slug "$name")
  [[ -e docs/$folder/$page.md ]] && { echo "That file name is taken."; continue; }
  n=$((n + 1)); added=$((added + 1))
  make_page "$name" "$page" "$n"
done
echo "Added $added page(s) to '$section'. Images go in assets/images/$folder/"
