---
tags: [git, github-pages, exercise-library]
---
# Publishing

My local preview is not the published site. A Git push starts the included GitHub Actions workflow, which installs locked dependencies, runs tests, generates pages, builds with Zensical, and publishes to Pages.

Before the first deployment, enable **GitHub Actions** as the repository's Pages source. Follow the exact first-run Git commands in README.md. Add the real published URL to `site_url` in `zensical.toml`.

Later changes use:

```powershell
uv run python scripts/site.py build
git add .
git commit -m "Update exercise library"
git push
```

No remote repository was created by this package. The site is not yet published. The GitHub workflow cannot be fully verified until it runs in your own repository.
