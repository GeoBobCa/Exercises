---
tags: [decisions, exercise-library]
---
# V1 decisions

| Decision | Reason |
| --- | --- |
| Zensical static site | Familiar editing/publishing workflow and no running application server |
| YAML input | Readable exercise data with reusable IDs |
| JSON output | A future Python toy or browser tool can reuse normalized links |
| Explicit small modules | Easier inspection, relearning, and changes |
| Click-to-load players | Pages remain readable before contacting YouTube |
| Ordinary YouTube links alongside embeds | Fallback for restricted embedding and phone preferences |
| Native playlists | Whole-video playback without a custom sequence controller |
| Public V1 | Matches the current scope; authentication can be a hosting decision later |

The site is separate from Bob's desktop Toybox. Later the Toybox could open its published URL without making the projects depend on each other.
