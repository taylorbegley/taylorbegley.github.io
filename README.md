# taylorbegley.com

The source for Taylor Begley's academic website, live at
<https://www.taylorbegley.com> and hosted by GitHub Pages from the `docs` folder.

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
| `CLAUDE.md` | Instructions Claude reads at the start of every session here: how changes get made and published. |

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

## Publishing a change

After `python build.py`, the change is only on this computer. Uploading it to
GitHub (ask Claude to "publish the site") puts it online within a minute or two.

## Settings worth knowing

- `indexable` in `site.toml`: `true` lets search engines list the site.
- `docs/CNAME` (written by the build) tells GitHub the site's address. The
  domain's records live at Name.com: `www` points to `taylorbegley.github.io`,
  and four `A` records point the bare domain at GitHub.
- To go back to the old Google Site, change the `www` record's answer at
  Name.com back to `ghs.googlehosted.com`.
