---
tags: [python, architecture, exercise-library]
---
# Small modules

| Component | One responsibility |
| --- | --- |
| `scripts/site.py` | Parse a command and orchestrate imported functions |
| `catalog.py` | Load YAML, validate fields, and resolve references |
| `video.py` | Normalize YouTube references and times |
| `render.py` | Build pages from validated data |
| `generate.py` | Write recognized generated files and JSON |
| `watch.py` | Regenerate YAML-driven content during preview |
| `logging_setup.py` | Configure console and rotating logs |
| `docs/assets/site.js` | Load players on click and filter exercise cards |

The Python code runs at build time on my computer or in GitHub Actions. The published site is HTML, CSS, JavaScript, and JSON. It does not run Python on my phone.

**Experiment:** change one button label in `render.py`, restart the preview, and find the change. Then restore it.
