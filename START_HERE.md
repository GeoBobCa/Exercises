# Start here

1. Extract the ZIP and open **Exercise-Library** in VS Code.
2. Run these commands in that folder's terminal:

```powershell
uv sync --locked
uv run python scripts/site.py serve
```

3. Open **http://127.0.0.1:8000** on the computer.
4. Edit `data/exercises.yaml`. Change one title or favourite flag and save. The preview updates automatically.
5. Replace a `video: null` entry with your own video link and start time. Examples are in `notes/Editing-Content.md`.

**First useful goal:** fill in one routine with videos you already use. The starter names, doses, and routine arrangements are editable placeholders.

README.md covers phone previews, playlists, GitHub Pages publishing, logs, and troubleshooting. You can also run the predefined **Site** tasks from VS Code's **Terminal → Run Task** menu.

Keep your edits in YAML. The homepage and pages under `docs/generated/` are regenerated.
