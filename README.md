# Deutsch als Fremdsprache

<img src="brand/icon.png" alt="Deutsch als Fremdsprache" width="64" align="right">

Open teaching materials by **S. Le Boulanger**, part of
[Boulingua](https://boulingua.github.io/website/).

The [German course site](https://boulingua.github.io/daf/) offers **20 courses and 240 units**. Each course has 12 units.

| Path | Courses | Units |
| --- | ---: | ---: |
| [CEFR A1, A2, B1, B2 and C1](https://boulingua.github.io/daf/uebersicht/) | 5 | 60 |
| [G+M, grades 5–10](https://boulingua.github.io/daf/track_gm/) | 6 | 72 |
| [E, grades 5–13](https://boulingua.github.io/daf/track_e/) | 9 | 108 |

Each unit has a separate practice assessment. There are 720 lesson PDFs
(slides, learner worksheets and teacher worksheets) and 480 assessment PDFs
(learner and teacher editions), each with a first-page preview.
The [boulinguaLab R package](https://github.com/boulingua/boulinguaLab) provides
course databases and an interactive Shiny interface. The printable materials
remain on the German course site.

The site uses Hugo and the shared `kit` module. Authoring sources are Markdown leaf
bundles under `content/`. The school units use original fictional situations and
a shared progression of language workshops. Illustrations are drawn from the
[Boulingua collection](https://github.com/boulingua/illustrations) under
CC BY-SA 4.0. The proposed CEFR mappings and practice assessments still require
educational review.

### Rebuild the school materials

Keep a matching `illustrations` checkout beside this repository. For the print
editions install Lato Regular and Bold from the Debian `fonts-lato` package and
the Python packages PyYAML, PyMuPDF, ReportLab and CairoSVG. The source files in
`scripts/schule/` hold the teaching situations and language workshops.
Run `python3 scripts/schule/ausgabe.py --print` to rebuild both school pathways,
the matching print editions, previews, thumbnail checksums and proposed
curriculum mappings. Omit `--print` to update the pages only.
Run `python3 scripts/schule/verify.py` with the same print dependencies to
compare the embedded artwork with the source plates and check the 900 school
PDFs, their previews, distinct tasks and the separation of answer keys.

## Try the current development version

Prerequisites: Hugo **extended 0.159.2**, Go **1.26.1**, Python **3.12** and Node
**22**. Keep the matching `kit`, `curriculum` and `.github` checkouts beside this
repository. The refinement branch is a coordinated release candidate;
its changes have not yet been published as a compatible release set.

From this repository:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r ../kit/requirements.txt
npm ci --prefix ../kit
npm ci
go work init ../kit
export HUGO_MODULE_WORKSPACE="$PWD/go.work"
python ../kit/bin/kit build .
mkdir -p build/preview
ln -s "$PWD/public" build/preview/daf
python -m http.server 1317 --bind 127.0.0.1 --directory build/preview
```

Open `http://127.0.0.1:1317/daf/`. For an interactive preview, use `hugo server --bind 127.0.0.1` after the build
and open the address Hugo prints. The production-style build includes the
Pagefind search index and material-discovery data. A plain root HTTP server
needs the `/daf/` URL prefix; see kit's preview instructions for that layout.

Run the release checks with the same checkouts:

```sh
npm exec --prefix ../kit -- playwright install chromium
python ../kit/bin/kit check . --ci \
  --owner-root curriculum=../curriculum --owner-root .github=../.github
```

On Linux, use `playwright install --with-deps chromium` to install required
browser libraries. These checks currently report historical audio provenance
and missing pronunciation-review evidence as release blockers; they must not
be bypassed to publish.

## Use and maintain

Browse units from the course menu. Search finds indexed teaching pages; the
materials page supports filtering and direct PDF downloads. The network view is
optional. Text remains available when a recording is absent.

Edit the source bundle, then rebuild and review the rendered unit. Generate new
PDFs or audio deliberately with kit, review their contents, and commit source,
manifest and artifacts together. CI verifies committed materials; it does not
silently regenerate them. Preserve all published URLs and counting-mark locks.

The curriculum manifest is `curriculum.yml`. Descriptor mappings remain
proposed until reviewed. [REFINEMENT.md](REFINEMENT.md) records current findings,
verification and remaining release work. Older roadmap/handover documents are
historical evidence where they disagree with this build path.

## Licence and citation

Original teaching content: **CC BY-SA 4.0**, attributed to **S. Le Boulanger**.
Code: **MIT**. See the licence files and `NOTICE.md` for third-party terms.

Le Boulanger, S. (2026). *Deutsch als Fremdsprache*. Boulingua.
<https://boulingua.github.io/daf/>
