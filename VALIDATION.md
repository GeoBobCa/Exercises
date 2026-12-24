# Validation — 22 December 2026

## Passed

- Locked uv dependency installation on Python 3.12.16.
- **19 automated tests** covering YAML validation, duplicate IDs/keys, missing references, time conversion, URL normalization, absolute stop times, escaped page content, guarded regeneration, stale-page removal, and preview-watcher behavior.
- Zensical 0.1.7 production build: **No issues found**.
- All local page and asset links in the built HTML resolve, including routine/exercise cross-links.
- Real local preview HTTP smoke test: the homepage was served, a temporary YAML edit appeared automatically, and restoring the original content refreshed it again.
- Python syntax compilation and public code docstring checks.
- JavaScript syntax check with Node, and JSON parsing of VS Code settings/tasks.

## Not verified here

- Visual rendering or touch interaction on an actual phone. A browser runtime could not be launched in the authoring environment; a browser download was blocked. Mobile styling and player controls still need a device check.
- Live YouTube playback, ad behavior, account restrictions, or current embedding permission. The sample video listing was found in web search. Browser-side player interactions were not executed here.
- Native playlist playback with your chosen playlists; starter playlist slots are empty.
- GitHub Actions execution and deployed Pages URL. No repository was created remotely and nothing was pushed or deployed.
- Windows-specific environment setup or firewall behavior.

## Phone check

1. Run the preview on your computer with `--host 0.0.0.0` as described in README.md, or publish and use the HTTPS URL.
2. Open Start and select a routine; check that the cards and buttons fit without horizontal scrolling.
3. Search Exercises for `balance`, then clear the search.
4. Open the seated-video sample and tap **Watch from 0:00**. Check the **Open in YouTube** fallback.
5. Add your own timestamped video and a playlist URL in YAML. Verify the desired position and playlist playback.
6. Add the published site to your phone's home screen if useful.
