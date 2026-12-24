---
tags: [yaml, content, exercise-library]
---
# Editing content

YAML is the editable source. Generated Markdown and JSON are outputs.

## One exercise

Add an item under `exercises:` in `data/exercises.yaml`. Use two spaces for indentation. IDs stay lowercase with hyphens. Text is plain text; HTML and Markdown markup in these fields are displayed literally.

```yaml
  - id: my-new-exercise
    title: "My new exercise"
    category: "Mobility"
    summary: "Why I keep this exercise handy."
    instructions:
      - "My first technique reminder."
      - "My second technique reminder."
    dose: "My chosen amount"
    equipment: "My equipment"
    favorite: true
    video: null
    notes: "Anything else I want to remember."
```

Replace `video: null` with a video mapping once you choose a demonstration. Use a real video URL:

```yaml
    video:
      url: "PASTE_YOUR_ACTUAL_YOUTUBE_LINK_HERE"
      start: "2:35"
      end: "3:05"
```

These example times explain the format; they are not verified positions in any specific video. `end` is optional. It is the absolute stop position, not the clip length.

## One routine

Under `routines:` in `data/routines.yaml`:

```yaml
  - id: my-new-routine
    title: "My new routine"
    summary: "When I use it."
    exercises:
      - my-new-exercise
      - my-cool-down
    playlist_ids: []
```

The list order is the displayed order. A referenced exercise must already exist. Changing an exercise ID also requires updating routines that refer to it.

## One playlist

Under `playlists:` in `data/playlists.yaml`:

```yaml
  - id: my-activity-playlist
    title: "My activity playlist"
    summary: "Videos I want for this activity."
    url: null
```

Replace `null` with your actual YouTube playlist URL. Optionally put `my-activity-playlist` in a routine's `playlist_ids` list. A list item with a full URL must be quoted if it contains YAML-special characters; quoting all URLs and display text is a good habit.

## When something is wrong

Run `uv run python scripts/site.py check`. Errors identify the collection and, where available, the record. Unknown fields are rejected so a misspelled `favorite` does not quietly do nothing. The loader also rejects duplicate keys, duplicate IDs, missing references, and malformed times.
