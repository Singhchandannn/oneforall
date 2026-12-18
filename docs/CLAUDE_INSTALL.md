# Oneforall 1.1.0 for Claude

## Choose one upload

| Claude destination | Release file | Contents |
|---|---|---|
| Customize → Plugins → upload a custom plugin | `oneforall-plugin.zip` | The complete library, all 99 styles, posters, examples, motion clips, guides and tools |
| Customize → Skills → + → Create skill → Upload a skill | `oneforall-skill.zip` | All 99 style guides and demo notes, 15 categories, seven looks, templates and core tools |

Download the named ZIP from [Releases](https://github.com/singhchandannn/oneforall/releases/latest). Leave it zipped. Pick **one** edition to avoid duplicate entries. A GitHub source download such as `oneforall-main.zip` is intended for source browsing. The extra folder can prevent detection of the plugin manifest.

### Claude Desktop or web

1. Open [Customize](https://claude.ai/customize). If the desktop app shows a separate Cowork tab, open Cowork first.
2. Open **Plugins** and choose the option to upload a custom plugin. Select `oneforall-plugin.zip`. The manifest is at `.claude-plugin/plugin.json` directly inside the ZIP. Confirm the name **oneforall** and enable it.
3. If only Skills is available, follow the second row above and select `oneforall-skill.zip` instead. The first folder is `oneforall` and contains `SKILL.md`. Use this edition when the upload dialog mentions a 30 MB skill limit.
4. Start a fresh chat or task. Type `/` and choose **oneforall**. Try the following prompt.

> Use oneforall. Read the local style catalog, report the style and category counts, and compare Blueprint and Watercolor Brush. Do not render or download anything.

Expect **99 styles** across **15 categories**. A request for motion looks should find **seven**. The compact edition leaves out sample media, demo projects, visual galleries and some 3D assets. A client that mounts only the plugin skill directory can still use the bundled compact resources. Full examples need the full plugin root or a checkout.

### Claude Code

After the source update reaches GitHub, run these commands in a terminal with Git and Claude Code installed.

```powershell
claude plugin marketplace add singhchandannn/oneforall
claude plugin install oneforall@singhchandannn-oneforall
claude plugin list
```

Open a new Claude Code session and run `/oneforall:oneforall List the styles in Painting & Illustration.` For an existing installation use `claude plugin marketplace update singhchandannn-oneforall` followed by `claude plugin update oneforall@singhchandannn-oneforall`. The marketplace is for Claude Code. A direct Claude Desktop upload does not require it.

### Rendering

Catalog use does not need installed rendering tools. Actual video production needs a writable project folder and the tools described in the [rendering instructions](../README.md#set-up-rendering). On systems that keep installed plugins read-only, use a writable copy. If a browser is already installed, this PowerShell example selects it for the current terminal.

```powershell
$env:PLAYWRIGHT_CHROME = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
python -X utf8 scripts/check.py --strict
```

A missing executable or optional voice model is a rendering dependency issue. Re-uploading the plugin will not install it.

## Publish the update to the existing GitHub repository

Use this once to apply the 1.1.0 patch to the existing repository. If the new files are already present in your GitHub branch, skip to **Create a release**. For a working copy with a missing Git history folder, a fresh clone preserves the remote history. Keep your old local folder and any uncommitted work.

### 1. Get a clean checkout on Windows

Place the supplied `oneforall-github.patch` in your Windows Downloads folder. Open **PowerShell** where Git for Windows is installed. Run the blocks in the same window. If any command reports an error, stop at that line. Sign in to GitHub in your browser if Git asks.

```powershell
$downloads = Join-Path $HOME 'Downloads'
$patch = Join-Path $downloads 'oneforall-github.patch'
if (!(Test-Path -LiteralPath $patch -PathType Leaf)) { throw "Missing $patch" }
$repo = Join-Path $downloads 'oneforall-publish-110'
if (Test-Path -LiteralPath $repo) { throw 'Choose an unused clone folder.' }
git clone --branch main https://github.com/singhchandannn/oneforall.git $repo
if ($LASTEXITCODE -ne 0) { throw 'Clone failed. Check your connection and repository access.' }
Set-Location -LiteralPath $repo
git status -sb
```

### 2. Apply and inspect the changes

```powershell
git apply --check --index "$patch"
if ($LASTEXITCODE -ne 0) { throw 'Patch does not match this checkout. Check whether the update is already present.' }
git apply --index "$patch"
if ($LASTEXITCODE -ne 0) { throw 'Patch was not applied.' }
git diff --cached --check
git diff --cached --stat
```

Expect seven changed paths. They are the two manifests, the Claude skill entry, the package builder, the inventory check, this guide and the README. The existing style and media files stay in place. No ZIP belongs in this commit. If the patch fails, inspect the branch and stop before committing. Avoid initializing a separate repository or force-pushing.

### 3. Validate and build

Use Python 3.11 or later. Run `python --version` first. If your setup uses `py`, use `py -3` in place of `python`. The package builder uses only the Python standard library.

```powershell
python -X utf8 scripts/package_claude.py
if ($LASTEXITCODE -ne 0) { throw 'Package checks failed.' }
Get-ChildItem -LiteralPath .\.release -Filter '*.zip'
git status --short
```

Both named release files appear in `.release`. The builder verifies the manifests, paths, style inventory, size budgets and every archived file. If Claude Code is installed, also run these checks.

```powershell
claude plugin validate .\.claude-plugin\plugin.json
claude plugin validate .\.claude-plugin\marketplace.json
```

### 4. Commit and push the source

```powershell
git commit -m "Package oneforall as a Claude plugin and compact skill"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed. Check Git identity and the staged files.' }
git push origin main
if ($LASTEXITCODE -ne 0) { throw 'Push failed. Check GitHub access or branch protection.' }
git status -sb
git log -1 --oneline
```

Check [main on GitHub](https://github.com/singhchandannn/oneforall/tree/main). The new commit should show `.claude-plugin/plugin.json` and `skills/oneforall/SKILL.md`. If direct pushes are blocked by branch protection, run `git push origin HEAD:oneforall-claude-110` and open a pull request into `main`. Merge it before creating the release.

### 5. Create a release

1. Open [New release](https://github.com/singhchandannn/oneforall/releases/new).
2. Select **Choose a tag**, create `v1.1.0` and target the updated `main`. Use a new version if that tag already exists.
3. Enter **Oneforall 1.1.0 for Claude** as the title. In the description, tell users to choose the plugin ZIP for Plugins or the compact ZIP for Skills.
4. In the release assets area, attach `oneforall-plugin.zip` and `oneforall-skill.zip` from `Downloads\oneforall-publish-110\.release`. Wait for both uploads to finish. Leave the patch, the old source archives and the Git history folder off the release.
5. Click **Publish release**. Open the release and check that both named assets appear next to GitHub's automatic source archives. Download the plugin asset and follow the installation steps above.

## References

- [Claude plugins](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)
- [Custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- [Plugin structure](https://code.claude.com/docs/en/plugins/manifest-reference)
- [Claude Code marketplaces](https://code.claude.com/docs/en/plugins/create-marketplace)
- [GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)
