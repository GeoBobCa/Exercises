# My Movement Library

A personal exercise reference website: edit on your computer, use on your phone.

## Start in VS Code

1. Extract the ZIP completely into a permanent project folder.
2. Open **Exercise-Library** as the VS Code folder, not its parent.
3. Open the VS Code terminal. All commands below assume this project root.
4. Run:

```powershell
uv sync --locked
uv run python scripts/site.py serve
```

Open **http://127.0.0.1:8000** on the same computer. Stop the preview with **Ctrl+C**.

In VS Code, **Terminal → Run Task** offers check, generate, serve, build, and tests. Select the `.venv` Python interpreter when VS Code asks. Recommended extensions are provided.

## What works now

- Ten editable exercise entries, three starter routines, three empty playlist shelves.
- One real full-video playback example from West Suffolk NHS Foundation Trust, linked from its YouTube listing. It has no assumed exercise-specific timestamp.
- Large routine buttons, exercise search, favourites selected in YAML, and ordered routine pages with inline demonstrations.
- Timestamped YouTube links and click-to-load embedded players, including an optional absolute stop point.
- Native YouTube playlist links and embedded playlist playback once you add a playlist URL.
- YAML validation, automatic YAML regeneration during preview, Loguru logs, and a normalized public JSON catalog.
- A GitHub Pages workflow using uv's lockfile and tests.

The starter exercise names and routine arrangements are placeholders for your own choices, not prescribed exercise guidance. No API keys or database are needed. The website has no password in V1.

## Your normal editing workflow

Edit these files:

| File | Purpose |
| --- | --- |
| `data/exercises.yaml` | Exercises, notes, technique reminders, doses, favourite flags, video links and times |
| `data/routines.yaml` | Routine names and the exercise IDs in your preferred order |
| `data/playlists.yaml` | YouTube playlists grouped by activity |
| `docs/using-this-site.md` | Handwritten instructions for the published site |
| `docs/notes/` | Optional handwritten Markdown pages you add yourself |
| `zensical.toml` | Site name, navigation, published URL, and theme |

While `serve` is running, saving a YAML file regenerates the pages. Zensical refreshes the preview. Invalid edits produce an error in the terminal and keep the previous valid pages; correct the YAML and save again. Python generator/template edits require restarting the preview.

You can also generate manually:

```powershell
uv run python scripts/site.py check
uv run python scripts/site.py generate
uv run python scripts/site.py build
```

Generated content is `docs/index.md`, `docs/generated/`, and `docs/assets/catalog.json`. **Do not edit generated pages**: the next generation replaces them. Put personal exercise text in YAML or hand-written extra pages in `docs/notes/`. Add extra pages to `nav` in `zensical.toml` if you want them in the menu.

## Add your first demonstration

Replace `video: null` in an exercise with:

```yaml
video:
  url: "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
  start: "2:35"
  end: "3:05"   # optional; absolute point in the original video
```

The URL above is a template: replace it with your actual link. A URL pasted with `?t=155`, `&t=155`, or `?t=2m35s` is also recognized when you omit `start`. An explicit `start` overrides the URL's timestamp. Timestamp values can be integer seconds or quoted `MM:SS` / `HH:MM:SS`. Quote them to avoid YAML interpreting them as another type.

Ordinary **Open in YouTube** links start at the requested point and continue normally. Only the embedded player uses `end`. Start positions are subject to YouTube's keyframe precision. Some videos block embedding; the ordinary link is always provided. Embedding is loaded only after a click; browser policies may require another Play tap.

See [the editing guide](notes/Editing-Content.md) for complete examples.

## Playlists

In `data/playlists.yaml`, replace `url: null` with your playlist's YouTube link:

```yaml
url: "https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID"
```

Use your actual playlist ID. Public or unlisted playlists accessible to the viewer are the simplest option. Private playlists may require the correct signed-in YouTube account and may not embed. Adding a password to this site later would not grant access to a private YouTube playlist.

Playlists play complete videos. Routine pages present your selected exercises with individual timestamped demonstrations. Automatic sequencing of selected segments is deferred.

## Preview on your phone before publishing

```powershell
uv run python scripts/site.py serve --host 0.0.0.0 --port 8000
```

Connect phone and computer to the same trusted Wi-Fi. Find your computer's local IPv4 address with `ipconfig` and open `http://YOUR-COMPUTER-IP:8000` on the phone. Allow the preview server through Windows Firewall for your private network if needed. `127.0.0.1` on the phone means the phone itself, not your computer.

After publication, use the HTTPS Pages URL from anywhere and optionally add it to your phone's home screen. Your computer does not need to stay on for the published site. Video playback needs an internet connection.

## Git and GitHub Pages

A local Git repository was initialized while preparing this project. The ZIP intentionally excludes Git internals; initialize your own history after extraction:

```powershell
git init -b main
git add .
git commit -m "Create personal exercise library"
```

Create an empty GitHub repository without adding a README. Then use its actual URL:

```powershell
git remote add origin https://github.com/YOUR-NAME/YOUR-REPOSITORY.git
git push -u origin main
```

In GitHub: **Settings → Pages → Source → GitHub Actions**. If the first deployment ran before Pages was enabled, rerun the workflow from the Actions tab. Add your actual `https://YOUR-NAME.github.io/YOUR-REPOSITORY/` URL to `site_url` in `zensical.toml`, then commit and push that change. Repository-relative exercise links support project subpaths.

Future edits:

```powershell
uv run python scripts/site.py build
git add .
git commit -m "Update exercise reminders"
git push
```

The workflow validates, tests, regenerates, builds, and publishes. Pull requests build and test but do not deploy. Nothing has been pushed or published by this starter package.

## Tests and logs

```powershell
uv run python -m unittest discover -s tests -v
uv run python scripts/check_links.py
```

Console logs show progress and actionable errors. Rotating detail logs live in `logs/site.log`; logs are ignored by Git and are outside the published site. Dependencies are pinned in `uv.lock`. Upgrade deliberately with `uv lock --upgrade`, then rebuild and test.

The JSON export is in `docs/assets/catalog.json` and becomes public when published, just like your exercise pages. It is an output for future toys or other consumers; YAML remains the editable source.

## Learning notes

Small Obsidian-friendly notes in `notes/` explain the architecture, content workflow, publishing, decisions, and next steps. The Python modules have one responsibility each; the command script only orchestrates them.

## Sources and limits

- Zensical configuration and publishing: https://zensical.org/docs/customization/ and https://zensical.org/docs/publish-your-site/
- YouTube parameters: https://developers.google.com/youtube/player_parameters
- uv in GitHub Actions: https://docs.astral.sh/uv/guides/integration/github/
- Sample video: https://www.youtube.com/watch?v=vbXJGR4zd4o — West Suffolk NHS Foundation Trust, *10 minute seated exercise*. Listing verified by web search; actual playback availability can change.

See `VALIDATION.md` for the exact checks run and their limits. Passwords, cloud editing, exercise tracking, and automated excerpt playlists are intentionally later work.
