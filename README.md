# taylorbegley.com

The source for Taylor Begley's academic website. A preview is hosted at
<https://taylorbegley.github.io>; it has not yet replaced the site at
<https://www.taylorbegley.com>.

## Where things are

| Path | What it is |
|---|---|
| `content/site.toml` | All of the site's words and links. The only file to edit for content. |
| `build.py` | Turns the content file into the finished site. |
| `templates/` | The page layouts: `index.html` (the site) and `404.html` ("page not found"). |
| `assets/` | Styling (`css/site.css`), fonts, headshot, favicon. |
| `docs/` | The finished site, exactly as it will be served. Rebuilt every time `build.py` runs; never edit by hand. |
| `tools/` | Helpers: `serve.py` (preview), `check_site.py` (content and link check), `prep_headshot.py` (photo sizes). |
| `local.toml` | Private pointers to the CV and headshot in Dropbox. Never uploaded. |

## Everyday tasks

**See the site.** Ask Claude to "show me the site", or run this and open
<http://localhost:4173> in a browser:

```powershell
python tools/serve.py
```

**Change wording or add a paper.** Edit `content/site.toml` (each paper is one
`[[papers]]` block; order in the file is order on the site), then rebuild:

```powershell
python build.py
```

A new paper gets its BibTeX entry automatically. When you have reviewed the
content, also change `updated` near the top of `site.toml`; that is the "Last
updated" date in the footer.

**Update the CV.** Recompile `BegleyCV.pdf` in Dropbox as usual, then run
`python build.py`. The build always copies in the newest CV, and stops with a
message if it cannot find it.

**Check nothing is missing.**

```powershell
python tools/check_site.py --links
```

SSRN and journal sites answer `403` to automated checks; that is their robot
blocking, not a broken link.

## Before launch

`indexable = false` in `site.toml` asks search engines not to list the site.
It is switched to `true` as the last step of launch.
