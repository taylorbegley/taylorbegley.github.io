# Working on taylorbegley.com

This repository is Taylor Begley's academic website, live at
<https://www.taylorbegley.com>. Read `README.md` for the folder layout. This
file says how to work here.

## Who you are working with

Taylor is a finance professor, not a web developer, and is new to git and
GitHub. Explain in plain language, give click-by-click steps when Taylor has to
do something, and make design recommendations instead of asking Taylor to
decide everything. Taylor confirms steps by sending screenshots.

## The one rule that matters most

**A `git push` publishes to the live site within a minute or two.** So:

1. Make the change on this computer.
2. Run `python build.py`, then `python tools/check_site.py`.
3. Show Taylor the result in the local preview (`python tools/serve.py`, port 4173).
4. Push only after Taylor says yes. Then confirm the change is live.

Never edit anything in `docs/` by hand; the build recreates that folder.

## How the pieces fit

- `content/site.toml` holds every word and link. `build.py` (standard library
  only) fills `templates/*.html` and writes the finished site to `docs/`, which
  GitHub Pages serves from the `main` branch.
- The CV is not in this repository's source. `local.toml` (git-ignored) points
  to the CV PDF and the headshot on Taylor's computer; the build copies the CV
  into `docs/files/`. The CV's LaTeX source (`BegleyCV.tex`) sits beside that
  PDF and compiles with `pdflatex` (two passes).
- The domain's DNS records are at Name.com; hosting settings are in the GitHub
  repository's Pages settings. `README.md` lists the records and how to roll back.
  Fetch before pushing after any change to the Pages settings, because GitHub
  commits to `docs/CNAME` itself.

## The usual requests

**"I have a new working paper."**
1. Add a `[[papers]]` block to `content/site.toml` with `section = "working"`,
   title, coauthors, year, the SSRN link in both `url` and `ssrn`, and the
   abstract. Order in the file is order on the page.
2. Add the same paper to the CV's Working Papers list in `BegleyCV.tex`.

**"A paper got an R&R."** Set `status`, for example
`"Revise and resubmit at Review of Financial Studies"`, and add the matching
line to the CV.

**"A paper was accepted."** Move the block to the published group:
`section = "published"`, `journal`, `year = "Forthcoming"`, remove `status`.
Do the same in the CV.

**"A paper is published."** Set `year`, `details` (written like
`"70(12): 8484–8505"`), and `url` to the DOI link (`https://doi.org/...`); keep
`ssrn`. Update the CV entry to match.

For every one of these:

- **Use the journal's published title and abstract** once the paper is out.
  Taylor's rule. Crossref (`https://api.crossref.org/works/<doi>`) and OpenAlex
  usually have both; publisher sites block automated visitors.
- **Site and CV must agree** on title, coauthors, journal, year, pages, status,
  and paper order. If they disagree and it is not obvious which is right, list
  the differences and let Taylor rule before changing either.
- **Before editing the CV**, copy the `.tex` and `.pdf` to dated backups beside
  them. Recompile, look at the PDF, then run `python build.py` so the site
  picks up the new CV.
- **BibTeX entries are generated** from the same block. If a journal prints a
  coauthor's name differently from the display name, add it to `[bib_names]`.
- **Use `https://ssrn.com/abstract=NNNNNNN` for SSRN links.** The
  `abstract_id=` form on `ssrn.com` is dead.
- When Taylor has reviewed the content, update `updated` in `site.toml` (the
  footer's "Last updated" date).

**"Update my CV on the site."** Taylor recompiles the CV, or you do. Then
build, check, show, and push on Taylor's yes.

## Design decisions already made (do not reopen without being asked)

One page. Newsreader for the name and titles, Inter for everything else. A
slim Wildcat Blue (`#0033A0`) menu bar on warm white. Tall portrait right of
the name. Paper titles in dark ink, journal names in bold, no year column,
compact spacing, abstracts and BibTeX behind a click. Notes such as R&R and
"Editor's Choice" are plain text, never pill or badge shapes. No pale blue
bands. Personal Links stays, as a quiet block at the bottom. No University of
Kentucky or Gatton logos, and the footer keeps its "not an official University
of Kentucky page" line (UK web policy).

## Checks worth knowing

- `python tools/check_site.py --links` requests every link. SSRN and most
  publishers answer `403` to robots; that is not a broken link. Ask Taylor to
  click those.
- The build stops if the CV file cannot be found.
- After a push, confirm the live page matches `docs/index.html`.
