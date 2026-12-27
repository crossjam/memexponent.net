# memexponent.net

Source content (mostly Markdown) for the
[memexponent.net](https://memexponent.net) site.

```
uv sync
uv run post setup
uv run poe render_preview
```

Drafts live on per-post `draft/*` branches in the private `drafts`
remote; see `docs/POST.md`.

Writing a post:

- `uv run post draft new --edit` from a clean `main` starts `draft/<slug>`
- Write, preview with `uv run poe render_preview`, save with `uv run post draft save`
- `uv run post draft switch <slug>` resumes a draft, bringing in `main`'s changes
- `uv run post publish draft <slug> --push` publishes it
- `uv run poe rsync_upload` renders the site without drafts and deploys it
  (`--DRY_RUN 1` to look first; see `docs/POST.md`)

Versioning:

- `uv run poe version` shows the project version
- `uv run poe bump major|minor|patch` bumps it in `pyproject.toml` and
  `uv.lock` (`--DRY_RUN 1` to see the new version first); commit the result
