# JTD builder

A small tool for starting [Just the Docs](https://just-the-docs.com/) tutorial sites. You fill in a form, list your sections and pages, and get a complete site that publishes itself to GitHub Pages.

- **The builder:** <https://martinsolent.github.io/JTD-builder/builder.html>
- **Example site made with it:** <https://martinsolent.github.io/JTD-builder/>

This repository holds both: the builder, and an example site with placeholder pages.

## Static sites, briefly

A static site is a set of ready-made HTML, CSS and JavaScript files. The server sends them as they are, with no database or logins behind them. That makes the site cheap to host, quick to load and easy to keep in version control.

You don't have to write the HTML yourself. A static site generator turns plain Markdown files into web pages. Here the generator is [Jekyll](https://jekyllrb.com/), and [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) hosts the result. Each time you push to `main`, GitHub Actions rebuilds and republishes the site.

## Just the Docs

Just the Docs is a documentation theme for Jekyll. It provides the side menu, search and page layout. The builder is not part of the Just the Docs project; it writes the files that use the theme.

- [Documentation](https://just-the-docs.com/)
- [Theme source code](https://github.com/just-the-docs/just-the-docs)
- [Official site template](https://github.com/just-the-docs/just-the-docs-template)

This repository pins version 0.12.0 in the `Gemfile`, so a new theme release will not change your site until you change that number.

## Make a new site with the builder

1. Open the [builder](https://martinsolent.github.io/JTD-builder/builder.html). You can also download `builder.html` and open it offline.
2. Enter the site title, description, your GitHub user name and the new repository's name.
3. Choose the starting colours, search, the "Edit on GitHub" link and the table of contents on section pages.
4. Add your sections and pages. Page titles must be different from each other.
5. Click **Download site** and unzip the file. You now have a folder named after your repository, holding the whole site. No Terminal or Python is needed.

Then publish it with GitHub Desktop:

1. Choose **File > Add Local Repository** and pick the unzipped folder.
2. When it says the folder is not a Git repository, choose the link to create one. Leave the README box unticked, with no Git ignore and no licence.
3. Click **Publish repository** and untick **Keep this code private**.
4. On GitHub, go to **Settings > Pages > Source** and choose **GitHub Actions**.
5. Open **Actions > Deploy site to Pages** and click **Run workflow**. A run that failed before you set the source can be ignored.

If you already cloned an empty repository, copy everything inside the unzipped folder into it instead (press **Cmd + Shift + .** first to see hidden files), then commit and push.

**Other ways:** **Save setup file** keeps your answers for later, and `python3 scripts/jtd.py new setup.json ../my-site` builds the same site from it. **Copy setup for Claude** needs the `just-the-docs-setup` skill.

## Install this repository from a zip

1. On this repository's GitHub page, choose **Code > Download ZIP** and unzip it.
2. Create a new public repository on GitHub. Leave "Add a README" off, with no `.gitignore` or licence.
3. Clone the empty repository to your computer.
4. Copy everything **inside** the unzipped `JTD-builder-main` folder into the clone. On a Mac, press **Cmd + Shift + .** first, so that `.github`, `.githooks` and `.gitignore` are visible and get copied.
5. Edit `_config.yml`: change `title`, `description`, `url` (`https://your-user-name.github.io`) and the GitHub link.
6. Follow the publishing steps.

The zip includes the example pages. For a site with your own sections, use the builder instead.

## Publish

1. On GitHub, go to **Settings > Pages > Source** and choose **GitHub Actions**. Don't click "Configure" on the suggested Jekyll workflow; `.github/workflows/pages.yml` already does the job.
2. Commit and push to `main`.
3. Open the **Actions** tab and wait for a green tick.
4. Show the site's address on the repository page: click the cog beside **About**, tick **Use your GitHub Pages website**, and save. This is a one-off step done by hand.
5. Add a licence if the repository does not have one.

Your site will be at `https://your-user-name.github.io/your-repo-name/`.

## Edit your site

| To do this | Do this |
|---|---|
| Add a section | `./new-section.command` |
| Add pages to a section | `./new-page.command` |
| Add images | Put them in `assets/images/<section>/`, under 500 KB each |
| Check for problems | `python3 scripts/jtd.py check .` |

If the commands won't run after unzipping or copying, make them executable:

```
chmod +x new-section.command new-page.command .githooks/pre-commit
```

To shrink large images automatically before each commit (macOS), run this once in your clone:

```
git config core.hooksPath .githooks
```

## If you rename the repository

The site's address includes the repository name, and the links are set when the site is built. After a rename the old build gives broken links and 404 errors.

1. Change the GitHub link in `_config.yml`.
2. Push that change, or go to **Actions > Deploy site to Pages > Run workflow**.
3. Update any links to the old address, including those in this README.
4. In your clone, point Git at the new address: `git remote set-url origin https://github.com/your-user-name/new-name.git`

The workflow file needs no change, because it asks GitHub for the current address each time.

## Other problems

- **Nothing runs in Actions:** `.github` was probably left behind when copying.
- **404 on a new site:** check that the Pages source is GitHub Actions and the latest run is green.

## What's in here

| Path | Purpose |
|---|---|
| `builder.html` | The builder |
| `scripts/jtd.py` | Creates sites, checks them and regenerates the builder |
| `_config.yml`, `Gemfile` | Site settings and theme version |
| `index.md`, `docs/` | Home page and tutorial pages |
| `assets/images/` | Images, one folder per section |
| `_includes/` | Light/dark button and tickable checklists |
| `.github/workflows/pages.yml` | Builds and publishes the site |
| `.githooks/pre-commit` | Shrinks images and blocks broken image paths |

## Licence

[MIT](LICENSE), © 2026 Martin Reid. You're welcome to reuse and adapt it, keeping the copyright and licence notice. [Just the Docs](https://github.com/just-the-docs/just-the-docs) is a separate project with its own MIT licence.
