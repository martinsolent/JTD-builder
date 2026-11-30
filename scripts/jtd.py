#!/usr/bin/env python3
"""Just the Docs tutorial sites.  new SPEC.json OUTDIR  |  check SITEDIR  |  builder OUT.html"""
import json, re, subprocess, sys
from pathlib import Path

VERSION = "0.12.0"  # last tested theme version

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def q(s):
    return json.dumps(s, ensure_ascii=False)

def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")

def page(title, order, body, parent=None):
    fm = f"---\nlayout: default\ntitle: {q(title)}\nnav_order: {order}\n"
    if parent:
        fm += f"parent: {q(parent)}\n"
    return fm + "---\n\n# " + title + "\n\n" + body

TUTORIAL = """## What you'll do

One or two sentences on the finished result.

## Before you start

- Anything to install, sign up for or download

## Steps

### 1. First step

What to do, then what you should see.

<!-- ![Describe the screenshot](../../assets/images/SECTION/PAGE-01.png) -->

### 2. Next step

## Check your work

- [ ] How you know it worked

## If it goes wrong

{: .note }
Common problem and how to fix it.
"""

TICKBOXES = """<script>
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.task-list-item-checkbox').forEach(function (box, i) {
    var key = 'tick:' + location.pathname + ':' + i;
    box.disabled = false;
    box.setAttribute('aria-label', box.parentElement.textContent.trim());
    try { box.checked = localStorage.getItem(key) === '1'; } catch (e) {}
    box.addEventListener('change', function () {
      try { localStorage.setItem(key, box.checked ? '1' : '0'); } catch (e) {}
    });
  });
});
</script>
"""

TOGGLE = r"""<button type="button" id="theme-toggle" class="btn fs-2 mx-3 my-2" style="align-self: center; white-space: nowrap;"></button>
<script>
(function () {
  var button = document.getElementById('theme-toggle');
  var sheet = document.querySelector('link[rel="stylesheet"]');
  var start = '{{ site.color_scheme | default: "light" }}';
  var theme = start;
  try { theme = localStorage.getItem('theme') || start; } catch (e) {}
  function show() {
    sheet.href = sheet.href.replace(/just-the-docs-\w+\.css/, 'just-the-docs-' + theme + '.css');
    button.textContent = theme === 'dark' ? 'Light mode' : 'Dark mode';
  }
  button.addEventListener('click', function () {
    theme = theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme', theme); } catch (e) {}
    show();
  });
  show();
})();
</script>
"""

HOOK = r"""#!/bin/bash
# Shrinks new or changed images in assets/images before they are committed (macOS sips).
MAX=1600
LIMIT=500000
cd "$(git rev-parse --show-toplevel)" || exit 0
bad=0
root_images() {
  git show ":$1" | awk '/^[[:space:]]*```/{code=!code; next} !code' |
    sed -e 's/<!--.*-->//g' -e 's/`[^`]*`//g' |
    grep -E "!\[[^]]*\]\([[:space:]]*<?/([^/]|$)|<img[^>]*src=[\"']/([^/]|$)"
}
while IFS= read -r -d '' f; do
  hits=$(root_images "$f")
  [[ -z $hits ]] || { echo "$f: image path starts with / (use ../../assets/...): $hits"; bad=1; }
done < <(git diff --cached --name-only -z --diff-filter=AMR -- '*.md')
(( bad == 0 )) || exit 1
command -v sips >/dev/null || { echo "sips not found: images not shrunk"; exit 0; }
shopt -s nocasematch
while IFS= read -r -d '' f; do
  [[ $f =~ \.(jpg|jpeg|png)$ ]] || continue
  size=$(wc -c < "$f")
  wide=$(sips -g pixelWidth "$f" | awk '/pixelWidth/{print $2}')
  high=$(sips -g pixelHeight "$f" | awk '/pixelHeight/{print $2}')
  [[ -n $wide && -n $high ]] || continue
  big=0
  if (( wide > MAX || high > MAX )); then big=1; fi
  (( big == 1 || size > LIMIT )) || continue
  args=()
  if (( big == 1 )); then args+=(-Z "$MAX"); fi
  if [[ $f =~ \.(jpg|jpeg)$ ]]; then args+=(-s formatOptions 80); fi
  (( ${#args[@]} )) || { echo "Still large, check by hand: $f"; continue; }
  sips "${args[@]}" "$f" >/dev/null && git add -- "$f"
  echo "Shrunk $f: $size to $(( $(wc -c < "$f") )) bytes"
done < <(git diff --cached --name-only -z --diff-filter=AMR -- assets/images)
exit 0
"""

NEWSECTION = r"""#!/bin/bash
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
"""

NEWPAGE = r"""#!/bin/bash
# Double-click to add pages to an existing section.
exec bash "$(dirname "$0")/new-section.command" page
"""

def new(spec_file, out):
    spec = json.loads(Path(spec_file).read_text(encoding="utf-8"))
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; nothing written")
    version = spec.get("version", VERSION)
    sections = spec["sections"]
    titles = ["Home"] + [s["title"] for s in sections] + [t for s in sections for t in s["tutorials"]]
    clash = sorted({t for t in titles if [x.lower() for x in titles].count(t.lower()) > 1})
    if clash:
        sys.exit(f"Page titles must be unique: {clash}")
    slugs = [slug(s["title"]) for s in sections]
    if len(set(slugs)) != len(slugs) or not all(slugs):
        sys.exit("Section titles must give distinct folder names")

    cfg = [f"title: {q(spec['title'])}", f"description: {q(spec.get('description', ''))}",
           "theme: just-the-docs", f"color_scheme: {spec.get('color_scheme', 'dark')}",
           f"search_enabled: {str(spec.get('search', True)).lower()}"]
    user, repo = spec.get("user"), spec.get("repo")
    if user and repo:
        link = f"https://github.com/{user}/{repo}"
        cfg += [f"url: https://{user.lower()}.github.io", "aux_links:", f"  GitHub: {q(link)}"]
        if spec.get("edit_link"):
            cfg += ["gh_edit_link: true", f"gh_edit_repository: {q(link)}",
                    "gh_edit_branch: main", "gh_edit_view_mode: tree"]
    cfg += ["callouts:", "  note:", "    title: Note", "    color: purple",
            "  warning:", "    title: Warning", "    color: red",
            "exclude:", "  - Gemfile", "  - Gemfile.lock", "  - README.md",
            "  - scripts/", "  - new-section.command", "  - new-page.command", "  - vendor/"]
    if not spec.get("toc", True):
        cfg += ["defaults:", "  - scope:", '      path: ""', "    values:", "      has_toc: false"]
    write(out, "_config.yml", "\n".join(cfg) + "\n")
    write(out, "Gemfile", 'source "https://rubygems.org"\n\ngem "jekyll", "~> 4.4.1"\n'
          f'gem "just-the-docs", "{version}"\n')
    write(out, ".gitignore", "_site/\n.jekyll-cache/\n.sass-cache/\nvendor/\n.bundle/\n"
          "Gemfile.lock\n.DS_Store\n~$*\n")
    write(out, ".github/workflows/pages.yml", WORKFLOW)
    for rel, text in ((".githooks/pre-commit", HOOK), ("new-section.command", NEWSECTION),
                      ("new-page.command", NEWPAGE)):
        write(out, rel, text)
        (out / rel).chmod(0o755)
    write(out, "_includes/header_custom.html", TOGGLE)
    write(out, "_includes/head_custom.html", TICKBOXES)
    write(out, "README.md", f"# {spec['title']}\n\nBuilt with Just the Docs {version}.\n\n"
          "To publish: Settings > Pages > Source > GitHub Actions.\n\n"
          "Then click the cog beside About on the repository page and tick Use your GitHub Pages website.\n\n"
          "If you rename the repository, update the GitHub link in _config.yml and push to rebuild the site.\n\n"
          "Check before pushing: `python3 scripts/jtd.py check .`\n")
    write(out, "scripts/jtd.py", Path(__file__).read_text(encoding="utf-8"))

    listing = "".join(f"- **{s['title']}**: {s.get('summary', '')}".rstrip(": ") + "\n" for s in sections)
    write(out, "index.md", page("Home", 1, f"{spec.get('description', '')}\n\n## Tutorials\n\n{listing}"))
    for i, s in enumerate(sections, 2):
        sl = slug(s["title"])
        write(out, f"docs/{sl}/index.md", page(s["title"], i,
              f"{s.get('summary', 'What this section covers.')}\n\nWork through the pages in order.\n"))
        write(out, f"assets/images/{sl}/.gitkeep", "")
        for j, t in enumerate(s["tutorials"], 1):
            ts = slug(t)
            if not ts or ts == "index":
                sys.exit(f"Unusable page title: {t}")
            if (out / f"docs/{sl}/{ts}.md").exists():
                sys.exit(f"Two pages would share a file name: {t}")
            write(out, f"docs/{sl}/{ts}.md",
                  page(t, j, TUTORIAL.replace("SECTION", sl).replace("PAGE", ts), s["title"]))
    print(f"Created {out} with {len(titles)} pages, theme {version}")
    check(out)

def check(root):
    root = Path(root)
    try:
        names = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True,
                               check=True, text=True).stdout.split("\0")
        files = [root / n for n in names if n]
    except (subprocess.CalledProcessError, FileNotFoundError):
        files = []
    if not files:
        files = [p for p in root.rglob("*") if p.is_file()
                 and not {".git", "_site", "vendor"} & set(p.relative_to(root).parts)]
    problems, pages, total = [], {}, 0
    for need in (".github/workflows/pages.yml", ".gitignore"):
        if not (root / need).is_file():
            problems.append(f"{need} is missing (hidden files are easy to leave behind)")
    for p in files:
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        size = p.stat().st_size
        total += size
        if rel.startswith("vendor/"):
            if not any(x.startswith("vendor/ ") for x in problems):
                problems.append("vendor/ is committed: remove it from the repo")
            continue
        if p.suffix.lower() in {".zip", ".docx", ".psd"}:
            problems.append(f"{rel}: should this be public in the site?")
        if size > 500_000:
            problems.append(f"{rel}: {size / 1e6:.1f} MB, shrink it")
        if p.suffix == ".md":
            body = p.read_text(encoding="utf-8", errors="replace")
            body = re.sub(r"(?ms)^\s*```.*?^\s*```|<!--.*?-->|`[^`\n]*`", "", body)
            for hit in re.findall(r"""!\[[^\]]*\]\(\s*<?(/(?!/)[^)\s>]*)|<img[^>]*src=["'](/(?!/)[^"']*)""", body):
                problems.append(f"{rel}: image path starts with /: {hit[0] or hit[1]}")
            m = re.match(r"\s*---\r?\n(.*?)\r?\n---", p.read_text(encoding="utf-8", errors="replace"), re.S)
            if m:
                fm = {}
                for line in m[1].splitlines():
                    k, sep, v = line.partition(":")
                    if sep and not line.startswith(" "):
                        fm[k.strip()] = v.strip().strip("\"'")
                pages[rel] = fm
    titles = [f.get("title") for f in pages.values()]
    seen = {}
    for rel, fm in pages.items():
        parent, order = fm.get("parent"), fm.get("nav_order")
        if parent and parent not in titles:
            problems.append(f"{rel}: parent '{parent}' does not exist")
        if order:
            if (parent, order) in seen:
                problems.append(f"{rel}: same nav_order as {seen[(parent, order)]}")
            seen[(parent, order)] = rel
    for t in sorted({t for t in titles if t and titles.count(t) > 1}):
        problems.append(f"Title used more than once: {t}")
    gem = root / "Gemfile"
    if not gem.exists() or not re.search(r"just-the-docs[\"'],\s*[\"']\d+\.\d+\.\d+[\"']", gem.read_text()):
        problems.append("Theme version is not pinned in Gemfile")
    cfg = root / "_config.yml"
    if cfg.exists() and re.search(r"^remote_theme:", cfg.read_text(), re.M):
        problems.append("_config.yml uses remote_theme: switch to theme: just-the-docs")
    if total > 800_000_000:
        problems.append(f"Site files are {total / 1e9:.1f} GB; Pages limit is 1 GB")
    print("\n".join(problems) if problems else "Checks passed")

WORKFLOW = """name: Deploy site to Pages
on:
  push:
    branches: ["main"]
  workflow_dispatch:
permissions:
  contents: read
  pages: write
  id-token: write
concurrency:
  group: pages
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: ruby/setup-ruby@v1
        with:
          ruby-version: '3.3'
          bundler-cache: true
      - id: pages
        uses: actions/configure-pages@v6
      - run: bundle exec jekyll build --baseurl "${{ steps.pages.outputs.base_path }}"
        env:
          JEKYLL_ENV: production
      - uses: actions/upload-pages-artifact@v5
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
      - name: Remind about the About box
        run: |
          echo "Published: ${{ steps.deployment.outputs.page_url }}" >> "$GITHUB_STEP_SUMMARY"
          echo "First time? On the repository page, click the cog beside About and tick Use your GitHub Pages website." >> "$GITHUB_STEP_SUMMARY"
"""

BUILDER = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Just the Docs site builder</title>
<style>
body{font:15px/1.5 "DM Sans",system-ui,sans-serif;background:#0d1117;color:#e6edf3;margin:0;padding:16px}
main{max-width:960px;margin:auto;display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}
h1{max-width:960px;margin:0 auto 12px;font-size:22px}
.col{flex:1 1 320px;min-width:0}
.box{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:12px;margin-bottom:12px}
label{display:block;margin-bottom:8px}
input:not([type=checkbox]):not([type=file]),select{display:block;width:100%;box-sizing:border-box;font:inherit;background:#0d1117;color:inherit;border:1px solid #30363d;border-radius:6px;padding:6px}
button{font:inherit;background:#21262d;color:inherit;border:1px solid #30363d;border-radius:6px;padding:4px 10px;cursor:pointer}
.row{display:flex;gap:6px;margin-bottom:6px}
.row input{flex:1}
pre{font:13px/1.6 "JetBrains Mono",monospace;white-space:pre-wrap;margin:0}
</style>
<h1>Just the Docs site builder</h1>
<main>
<div class="col">
<div class="box">
<label>Site title<input id="title"></label>
<label>Description<input id="description"></label>
<label>GitHub user<input id="user" placeholder="your GitHub user name"></label>
<label>Repo name<input id="repo"></label>
<p><small>Create the repo on GitHub first with "Add a README" on, so GitHub Desktop can clone it. Choose no .gitignore or licence. The site's README replaces that one when you copy the files in. Add the licence later.</small></p>
<label>Starting colours<select id="color_scheme"><option value="dark">Dark</option><option value="light">Light</option></select></label>
<label><input type="checkbox" id="search" checked> Search</label>
<label><input type="checkbox" id="edit_link"> "Edit on GitHub" link</label>
<label><input type="checkbox" id="toc" checked> Table of contents on section pages</label>
<small>Always included: light/dark button, tickable checklists, image shrinking, new section and page commands.</small>
</div>
<div id="sections"></div>
<button id="add">Add section</button>
</div>
<div class="col">
<div class="box"><pre id="tree"></pre></div>
<div class="box" id="errors" role="status"></div>
<button id="zip"><strong>Download site</strong></button>
<button id="copy">Copy setup for Claude</button>
<button id="save">Save setup file</button>
<button id="clear">Start again</button>
<label>Load a saved setup<input type="file" id="load" accept=".json"></label>
<p id="message" role="status"></p>
<textarea id="out" hidden readonly rows="10" style="width:100%" aria-label="Setup text to copy"></textarea>
</div>
</main>
<script type="application/json" id="data">__DATA__</script>
<script>
const $ = id => document.getElementById(id);
const text = ['title', 'description', 'user', 'repo', 'color_scheme'], ticks = ['search', 'edit_link', 'toc'];
let sections = [{title: '', summary: '', tutorials: ['']}];
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');

function el(tag, props, ...kids) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
}
function field(label, value, set) {
  const input = el('input', {value: value, placeholder: label, oninput: () => { set(input.value); update(); }});
  input.setAttribute('aria-label', label);
  return input;
}
function controls(list, i, what) {
  const make = (face, name, act) => {
    const b = el('button', {type: 'button', textContent: face, onclick: () => { act(); render(); }});
    b.setAttribute('aria-label', name + ' ' + what);
    return b;
  };
  const move = to => { if (to >= 0 && to < list.length) list.splice(to, 0, list.splice(i, 1)[0]); };
  return [make('↑', 'Move up', () => move(i - 1)), make('↓', 'Move down', () => move(i + 1)), make('✕', 'Remove', () => list.splice(i, 1))];
}
function render() {
  $('sections').replaceChildren(...sections.map((s, i) => el('div', {className: 'box'},
    el('div', {className: 'row'}, field('Section name', s.title, v => s.title = v), ...controls(sections, i, 'section')),
    el('div', {className: 'row'}, field('Short description', s.summary, v => s.summary = v)),
    ...s.tutorials.map((p, j) => el('div', {className: 'row'}, field('Page name', p, v => s.tutorials[j] = v), ...controls(s.tutorials, j, 'page'))),
    el('button', {type: 'button', textContent: 'Add page', onclick: () => { s.tutorials.push(''); render(); }}))));
  update();
}
function spec() {
  const out = {};
  text.forEach(k => out[k] = $(k).value.trim());
  ticks.forEach(k => out[k] = $(k).checked);
  out.sections = sections.map(s => ({title: s.title.trim(), summary: s.summary.trim(), tutorials: s.tutorials.map(p => p.trim()).filter(Boolean)}));
  return out;
}
function problems(s) {
  const found = [], titles = ['home'], folders = [];
  if (!s.title) found.push('Add a site title.');
  if (!/^[A-Za-z0-9-]+$/.test(s.user)) found.push('Add your GitHub user name.');
  if (!/^[A-Za-z0-9._-]+$/.test(s.repo)) found.push('Add a repo name without spaces.');
  if (!s.sections.length) found.push('Add a section.');
  const check = name => {
    if (!slug(name) || slug(name) === 'index' || /["\\]/.test(name)) found.push('Use a plain name for "' + name + '".');
    if (titles.includes(name.toLowerCase())) found.push('"' + name + '" is used twice.');
    titles.push(name.toLowerCase());
  };
  s.sections.forEach(x => {
    if (!x.title) { found.push('Name every section.'); return; }
    check(x.title);
    if (folders.includes(slug(x.title))) found.push('Two sections would share a folder: ' + x.title);
    folders.push(slug(x.title));
    if (!x.tutorials.length) found.push('Add a page to ' + x.title + '.');
    x.tutorials.forEach(check);
    if (new Set(x.tutorials.map(slug)).size < x.tutorials.length) found.push('Two pages in ' + x.title + ' would share a file name.');
  });
  return found;
}
function update() {
  const s = spec();
  $('tree').textContent = [s.title || 'Untitled', '  Home', ...s.sections.flatMap(x => ['  ' + (x.title || '(section)'), ...x.tutorials.map(p => '      ' + p)])].join('\n');
  const found = problems(s);
  $('errors').textContent = found.join(' ') || 'Ready.';
  $('errors').style.color = found.length ? '#ff7b72' : '#7ee787';
  $('message').textContent = '';
  $('out').hidden = true;
  try { localStorage.setItem('jtd-builder', JSON.stringify({...s, sections: sections})); } catch (e) {}
}
function restore(data) {
  if (!Array.isArray(data.sections)) throw new Error('not a setup');
  const next = data.sections.map(s => ({title: String(s.title || ''), summary: String(s.summary || ''), tutorials: s.tutorials.map(String)}));
  text.forEach(k => { if (typeof data[k] === 'string') $(k).value = data[k]; });
  ticks.forEach(k => { if (typeof data[k] === 'boolean') $(k).checked = data[k]; });
  sections = next;
  render();
}
function ready() {
  const s = spec(), found = problems(s);
  $('message').textContent = found.length ? 'Fix the problems above first.' : '';
  return found.length ? null : s;
}
text.concat(ticks).forEach(k => $(k).addEventListener('input', update));
$('add').onclick = () => { sections.push({title: '', summary: '', tutorials: ['']}); render(); };
$('copy').onclick = () => {
  const s = ready();
  if (!s) return;
  const prompt = 'Use the just-the-docs-setup skill to set up a new site in this folder with this spec:\n' + JSON.stringify(s, null, 2);
  const fallback = () => { $('out').value = prompt; $('out').hidden = false; $('out').select(); $('message').textContent = 'Copy the text below.'; };
  if (!navigator.clipboard) return fallback();
  navigator.clipboard.writeText(prompt).then(() => $('message').textContent = 'Copied. Paste it into Claude.', fallback);
};
$('save').onclick = () => {
  const s = ready();
  if (!s) return;
  const link = el('a', {href: URL.createObjectURL(new Blob([JSON.stringify(s, null, 2)], {type: 'application/json'})), download: s.repo + '-setup.json'});
  link.click();
};
const DATA = JSON.parse($('data').textContent);
// Mirrors new() in jtd.py: change both together, then compare their output.
function siteFiles(s) {
  const files = [], q = JSON.stringify, add = (name, text, mode) => files.push({name, text, mode: mode || 0o644});
  const page = (title, order, body, parent) => '---\nlayout: default\ntitle: ' + q(title) + '\nnav_order: ' + order + '\n' + (parent ? 'parent: ' + q(parent) + '\n' : '') + '---\n\n# ' + title + '\n\n' + body;
  const cfg = ['title: ' + q(s.title), 'description: ' + q(s.description), 'theme: just-the-docs', 'color_scheme: ' + s.color_scheme, 'search_enabled: ' + s.search];
  if (s.user && s.repo) {
    const link = 'https://github.com/' + s.user + '/' + s.repo;
    cfg.push('url: https://' + s.user.toLowerCase() + '.github.io', 'aux_links:', '  GitHub: ' + q(link));
    if (s.edit_link) cfg.push('gh_edit_link: true', 'gh_edit_repository: ' + q(link), 'gh_edit_branch: main', 'gh_edit_view_mode: tree');
  }
  cfg.push('callouts:', '  note:', '    title: Note', '    color: purple', '  warning:', '    title: Warning', '    color: red',
    'exclude:', '  - Gemfile', '  - Gemfile.lock', '  - README.md', '  - scripts/', '  - new-section.command', '  - new-page.command', '  - vendor/');
  if (!s.toc) cfg.push('defaults:', '  - scope:', '      path: ""', '    values:', '      has_toc: false');
  add('_config.yml', cfg.join('\n') + '\n');
  add('Gemfile', 'source "https://rubygems.org"\n\ngem "jekyll", "~> 4.4.1"\ngem "just-the-docs", "' + DATA.version + '"\n');
  add('.gitignore', '_site/\n.jekyll-cache/\n.sass-cache/\nvendor/\n.bundle/\nGemfile.lock\n.DS_Store\n~$*\n');
  add('.github/workflows/pages.yml', DATA.workflow);
  add('.githooks/pre-commit', DATA.hook, 0o755);
  add('new-section.command', DATA.newsection, 0o755);
  add('new-page.command', DATA.newpage, 0o755);
  add('_includes/header_custom.html', DATA.toggle);
  add('_includes/head_custom.html', DATA.tickboxes);
  add('README.md', '# ' + s.title + '\n\nBuilt with Just the Docs ' + DATA.version + '.\n\n'
    + 'To publish: Settings > Pages > Source > GitHub Actions.\n\n'
    + 'Then click the cog beside About on the repository page and tick Use your GitHub Pages website.\n\n'
    + 'If you rename the repository, update the GitHub link in _config.yml and push to rebuild the site.\n\n'
    + 'Check before pushing: `python3 scripts/jtd.py check .`\n');
  add('scripts/jtd.py', DATA.script);
  const listing = s.sections.map(x => ('- **' + x.title + '**: ' + x.summary).replace(/[: ]+$/, '') + '\n').join('');
  add('index.md', page('Home', 1, s.description + '\n\n## Tutorials\n\n' + listing));
  s.sections.forEach((x, i) => {
    const folder = slug(x.title);
    add('docs/' + folder + '/index.md', page(x.title, i + 2, x.summary + '\n\nWork through the pages in order.\n'));
    add('assets/images/' + folder + '/.gitkeep', '');
    x.tutorials.forEach((t, j) => add('docs/' + folder + '/' + slug(t) + '.md',
      page(t, j + 1, DATA.tutorial.split('SECTION').join(folder).split('PAGE').join(slug(t)), x.title)));
  });
  return files;
}
// A plain (uncompressed) ZIP that keeps Unix permissions, so the commands stay runnable.
function zip(folder, files) {
  const enc = new TextEncoder(), table = Array.from({length: 256}, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
  const crc = bytes => (bytes.reduce((c, b) => table[(c ^ b) & 255] ^ (c >>> 8), 0xffffffff) ^ 0xffffffff) >>> 0;
  const record = fields => { const out = []; fields.forEach(([size, v]) => { for (let i = 0; i < size; i++) out.push((v >>> (8 * i)) & 255); }); return new Uint8Array(out); };
  const now = new Date(), time = (now.getHours() << 11) | (now.getMinutes() << 5) | (now.getSeconds() >> 1);
  const date = ((now.getFullYear() - 1980) << 9) | ((now.getMonth() + 1) << 5) | now.getDate();
  const parts = [], index = [];
  let offset = 0;
  files.forEach(f => {
    const name = enc.encode(folder + '/' + f.name), data = enc.encode(f.text);
    const shared = [[2, 20], [2, 0x800], [2, 0], [2, time], [2, date], [4, crc(data)], [4, data.length], [4, data.length], [2, name.length], [2, 0]];
    const local = record([[4, 0x04034b50], ...shared]);
    parts.push(local, name, data);
    index.push(record([[4, 0x02014b50], [2, 0x314], ...shared, [2, 0], [2, 0], [2, 0], [4, ((0o100000 | f.mode) << 16) >>> 0], [4, offset]]), name);
    offset += local.length + name.length + data.length;
  });
  const size = index.reduce((n, p) => n + p.length, 0);
  const end = record([[4, 0x06054b50], [2, 0], [2, 0], [2, files.length], [2, files.length], [4, size], [4, offset], [2, 0]]);
  return new Blob([...parts, ...index, end], {type: 'application/zip'});
}
$('zip').onclick = () => {
  const s = ready();
  if (!s) return;
  el('a', {href: URL.createObjectURL(zip(s.repo, siteFiles(s))), download: s.repo + '.zip'}).click();
  $('message').textContent = 'Downloaded ' + s.repo + '.zip. Unzip it to get your site folder.';
};
$('clear').onclick = () => {
  if (!confirm('Clear everything?')) return;
  try { localStorage.removeItem('jtd-builder'); } catch (e) {}
  location.reload();
};
$('load').onchange = async () => {
  try { restore(JSON.parse(await $('load').files[0].text())); }
  catch (e) { $('message').textContent = 'That file is not a saved setup.'; }
  $('load').value = '';
};
try { restore(JSON.parse(localStorage.getItem('jtd-builder'))); } catch (e) { render(); }
</script>
</html>
"""

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "new":
        new(a[1], a[2])
    elif len(a) == 2 and a[0] == "check":
        check(a[1])
    elif len(a) == 2 and a[0] == "builder":
        data = json.dumps({"version": VERSION, "workflow": WORKFLOW, "hook": HOOK, "newsection": NEWSECTION,
                           "newpage": NEWPAGE, "toggle": TOGGLE, "tickboxes": TICKBOXES, "tutorial": TUTORIAL,
                           "script": Path(__file__).read_text(encoding="utf-8")}).replace("<", "\\u003c")
        Path(a[1]).write_text(BUILDER.replace("__DATA__", data), encoding="utf-8")
    else:
        sys.exit(__doc__)
