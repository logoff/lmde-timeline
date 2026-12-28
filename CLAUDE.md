# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A static Astro site with the in-world chronology of the RPG setting *La Marca del Este*, at
https://logoff.github.io/lmde-timeline/. The content and UI are in Spanish, and so are commits and docs. The data
comes from the official books published openly in the Codex de la Marca (github.com/diacritica/codexlmde).

## Commands

The `justfile` wraps everything, in the same style as the owner's notes-* repos: `serve-site`, `preview-site`, `build-site`,
`check`, plus `docker-serve-site` and `docker-build-site`, which mount `data/`, `src/` and `public/` into the image. The
Docker build recipe runs as `--user $(id -u):$(id -g)` so `dist/` doesn't end up owned by root.

- `npm run dev`: dev server at http://localhost:4321/lmde-timeline/ (the `base` path is set in `astro.config.mjs`).
- `npm run build`: builds a single static page into `dist/`.
- `npm run check`: validates `data/*.yaml`. CI runs it before the build, and a failure blocks the deploy.
- `scripts/fetch-sources.sh <file.pdf|file.rar> ...`: downloads books from the Codex into `sources/`
  (gitignored) and writes per-page text to `sources/text/<book>/NNNN.txt`, where NNNN is the PDF page. File names
  are the ones under `codex/content/es/posts/downloads/` in the Codex repo. Some files are in Git LFS and some are
  plain blobs, so the script tries both hosts. RAR5 archives need `unrar`, because the system `7z` has no RAR codec.
- `scripts/scan-dates.py [book ...]`: prints the dated mentions (years, C.V./a.V., "hace N años", eras) as TSV,
  with the PDF page and some context.

## Data model (the important part)

- `data/timeline.yaml` is one ordered list. **List position is the chronology.** Undated events are placed by hand
  between dated ones, so order matters even when there are no years. `src/lib/timeline.mjs` holds the schema (zod)
  and the checks: unique ids, known books, dated events in non-decreasing year order, and eras never going backwards.
- Every event has either `date.cv` (a year or a `[start, end]` range) or a `period` taken from `ERAS`. Dated events
  get their era from the year (`eraOfYear`). `date.av` keeps the Xorandor year as the book prints it.
- Calendar conversion: 1 a.V. = −70 C.V. and there is no year 0, so C.V. = a.V. − 70 for a.V. ≥ 71 and a.V. − 71
  for a.V. ≤ 70.
- `sources[].page` is the **printed** page. `data/sources.yaml` `pdfPageOffset` converts it to the PDF page
  (the `sources/text/` file names). Citations link to the book's Codex page, `codex` in `sources.yaml`: the raw PDF
  URLs on media.githubusercontent.com download the file instead of opening it. Check the offset for each new book against a page footer.
  A book that is not in the Codex gets no `codex` or `file`: it is cited without a link, and its passages are kept
  short (D1 *Dioses y clérigos* was like this until it was published in the Codex in December 2026).
- `scripts/fetch-sources.sh` names the text folders after the PDF inside the download (for RARs, e.g. `El Sello del
  Profeta`), not after the book id. `scan-dates.py` takes those folder names; renaming them to the id is handy.
- G5 dates by the Hijri calendar (A. H./D. H.). The timeline converts it with 1 D.H. = 211 C.V., the Gazetteer's
  year for Seif-Al-Din's election as caliph, and says so in each note.
- Use `note` for anything the books don't state outright: a deduced year, an estimated position or sources that
  disagree. Don't drop a conflicting source; keep both passages and explain the difference in the note.
- In flow-style YAML lists (`[a, b]`), a comma inside a title splits it into two titles. Use block lists for titles.

## Site

`src/pages/index.astro` is the whole UI: an era sidebar, one card per event and, in plain client-side JS, the
accent-insensitive search (synced to `?q=`), the book filter and the theme toggle. Styles are in
`src/styles/global.css` (system serif fonts, light and dark themes). The Umami tracker in `src/site.config.mjs` is
only rendered when `websiteId` is set.

## Codex watcher

`.github/workflows/codex-watch.yml` runs `scripts/check-codex.py` every day (stdlib only, no `npm ci`). The known
posts are in `data/codex-posts.txt`, one file name per line; some names contain spaces and accents. New posts open
an issue labelled `codex`, and the list is committed only after the issue exists, so a failure means a repeat
warning, never a lost one. `master` only takes PRs (ruleset), so the list goes to the `codex-watch` branch and a PR
from it; while that PR is open the watcher compares against that branch, so it doesn't repeat the issue. This needs
"Allow GitHub Actions to create and approve pull requests" turned on in the repo settings. Post files use CRLF and a
BOM. The Codex URL is the file name lowercased with spaces turned into hyphens, percent-encoded. `--init` rewrites the list without reporting anything.

## Deployment

`.github/workflows/build.yml` runs check and build on PRs. On pushes to `master` it also runs
`npx gh-pages -d dist --nojekyll`. `--nojekyll` is required because Jekyll would drop the `_astro/` folder.
