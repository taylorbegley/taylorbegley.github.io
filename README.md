# taylorbegley.com

The source for Taylor Begley's academic website. Design A is the chosen direction (B and C are
kept for reference for now). Nothing here is online yet.

## Where things are

| Path | What it is |
|---|---|
| `content/site.toml` | All of the site's words and links. The only file to edit for content. |
| `build.py` | Turns the content file into finished web pages. |
| `templates/designs/a`, `b`, `c` | The three design directions (layout and styling). |
| `assets/` | Fonts, headshot, favicon, shared styles. |
| `mockups/` | The finished pages. Rebuilt every time `build.py` runs; never edit by hand. |
| `tools/` | Helpers: `prep_headshot.py` (photo sizes), `check_site.py` (content and link check). |
| `local.toml` | Private pointers to the CV and headshot in Dropbox. Never uploaded. |

## Everyday tasks

**See the designs.** Ask Claude to "show me the site", or run this and open
<http://localhost:4173> in a browser:

```powershell
python tools/serve.py
```

The chosen design is at <http://localhost:4173/a/index.html>.

**Change wording or add a paper.** Edit `content/site.toml` (each paper is one
`[[papers]]` block; order in the file is order on the site), then rebuild:

```powershell
python build.py
```

**Update the CV.** Recompile `BegleyCV.pdf` in Dropbox as usual, then run
`python build.py`. The build always copies in the newest CV.

**Check nothing is missing.**

```powershell
python tools/check_site.py --links
```

SSRN and journal sites answer `403` to automated checks; that is their robot
blocking, not a broken link.
