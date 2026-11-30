# Build a documentation site with Just the Docs
Intro: Create a free documentation or tutorial website on GitHub Pages, then keep it up to date. For anyone documenting a product, writing tutorials or sharing information. Written for a Mac with GitHub Desktop.

Example used throughout: site title "My Product Docs", repo name "my-product-docs".
Sections: "Getting started" (pages "Install", "First run") and "Using the product" (pages "Daily tasks", "Troubleshooting").

## Part 1: set up the repository
01: 01-new-repository.png - GitHub's new repository form. Name my-product-docs, Public, README off, no .gitignore, no licence.
02: 02-clone.png - GitHub Desktop, cloning the empty repository.
03: 03-pages-source.png - Settings > Pages, Source set to GitHub Actions. Warning: don't click Configure on the suggested Jekyll workflow.

## Part 2: use the builder
04: 04-get-builder.png - JTD-builder repository, Code menu open on Download ZIP.
05: 05-builder-details.png - Builder (https://martinsolent.github.io/JTD-builder/builder.html) with site title, description, GitHub user and repo name filled in.
06: 06-builder-options.png - Starting colours, search, edit link and table of contents options.
07: 07-builder-sections.png - Both sections and four pages added, preview on the right showing Ready.
08: 08-save-setup.png - Save setup file button, with the downloaded file visible.
09: 09-generate.png - Terminal after running the command below, showing "Checks passed".
    cd ~/Downloads/JTD-builder-main
    python3 scripts/jtd.py new ~/Downloads/my-product-docs-setup.json ~/Downloads/my-product-docs-site
10: 10-copy-files.png - Finder with hidden files showing (Cmd + Shift + .), generated files copied into the clone. Warning: .github is easy to leave behind.
11: 11-commit-push.png - GitHub Desktop, files listed, message typed, then Commit to main and Push origin.
12: 12-actions-green.png - Actions tab with a green tick.
13: 13-about.png - Cog beside About, "Use your GitHub Pages website" ticked.
14: 14-live-site.png - The finished home page.

## Part 3: update the site
15: 15-edit-page.png - A page such as docs/getting-started/install.md open in a text editor.
16: 16-add-image.png - An image in assets/images/getting-started/ and the line that shows it on the page.
17: 17-new-page.png - Terminal running ./new-page.command.
18: 18-new-section.png - Terminal running ./new-section.command.
19: 19-check.png - Terminal running python3 scripts/jtd.py check .
20: 20-push-update.png - GitHub Desktop committing and pushing the change.
21: 21-updated-site.png - Live site showing the new page and image.
