"""Build taylorbegley.com from content/site.toml.

Usage (from the project folder):

    python build.py

Reads the words and links in content/site.toml, fills in the page
templates in templates/designs/, and writes finished pages into mockups/.
Uses only Python's standard library, so there is nothing to install.
"""
from __future__ import annotations

import datetime as _dt
import html
import re
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content" / "site.toml"
LOCAL = ROOT / "local.toml"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
OUT = ROOT / "mockups"

SECTION_TITLES = {
    "working": "Working Papers",
    "published": "Published and Forthcoming Papers",
}


# ----------------------------------------------------------------- helpers

def esc(text: str) -> str:
    """Make text safe to place inside HTML."""
    return html.escape(str(text), quote=True)


def tidy(text: str) -> str:
    """Collapse line breaks and repeated spaces into single spaces."""
    return re.sub(r"\s+", " ", str(text)).strip()


def slug(text: str) -> str:
    words = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-").split("-")
    return "-".join(words[:5])


def join_names(names: list[str]) -> str:
    names = [esc(n) for n in names]
    if len(names) <= 1:
        return "".join(names)
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + f", and {names[-1]}"


# ------------------------------------------------------------------ BibTeX

def tex(text: str) -> str:
    """Write text the way a .bib file expects it (LaTeX quotes, dashes, and escapes)."""
    text = tidy(text)
    for old, new in (("\\", ""), ("&", r"\&"), ("%", r"\%"), ("“", "``"), ("”", "''"),
                     ("‘", "`"), ("’", "'"), ("—", "---"), ("–", "--")):
        text = text.replace(old, new)
    return text


def bib_name(name: str, overrides: dict) -> str:
    """'Daniel Weagley' -> 'Weagley, Daniel', unless [bib_names] gives the published form."""
    if name in overrides:
        return overrides[name]
    first, _, last = name.rpartition(" ")
    return f"{last}, {first}" if first else name


def bib_key(p: dict) -> str:
    year = p.get("year", "").lower()
    words = [w for w in re.findall(r"[a-z]+", p["title"].lower()) if w not in ("the", "a", "an")]
    return f"begley{year}{words[0]}"


def bibtex(p: dict, person: dict, overrides: dict) -> str:
    """One paper as a BibTeX entry: @article if it has a journal, @unpublished otherwise."""
    authors = [person["bib_name"]] + [bib_name(n, overrides) for n in p.get("coauthors", [])]
    year = p.get("year", "")
    fields = [("author", " and ".join(authors)), ("title", "{" + tex(p["title"]) + "}")]
    if p.get("journal"):
        kind = "article"
        fields += [("journal", tex(p["journal"])), ("year", year.lower() if year.lower() == "forthcoming" else year)]
        m = re.match(r"^(\d+)\((\d+)\):\s*(\d+)\D+(\d+)$", p.get("details", ""))
        if m:
            fields += [("volume", m.group(1)), ("number", m.group(2)), ("pages", f"{m.group(3)}--{m.group(4)}")]
        if "doi.org/" in p.get("url", ""):
            fields.append(("doi", p["url"].split("doi.org/", 1)[1]))
    else:
        kind = "unpublished"
        fields += [("year", year), ("note", "Working paper")]
        if p.get("ssrn") or p.get("url"):
            fields.append(("url", p.get("ssrn") or p["url"]))
    width = max(len(k) for k, _ in fields)
    body = ",\n".join(f"  {k.ljust(width)} = {{{v}}}" for k, v in fields)
    return f"@{kind}{{{bib_key(p)},\n{body}\n}}"


# ------------------------------------------------------------------ papers

def render_paper(p: dict, bib: str = "") -> str:
    title = esc(tidy(p["title"]))
    url = p.get("url") or p.get("ssrn") or ""
    ssrn = p.get("ssrn", "")
    year = p.get("year", "")
    forthcoming = year.lower() == "forthcoming"

    title_html = f'<a href="{esc(url)}">{title}</a>' if url else title

    authors_html = ""
    if p.get("coauthors"):
        authors_html = f'<p class="paper-authors">with {join_names(p["coauthors"])}</p>'

    venue_bits = []
    if p.get("journal"):
        line = f'<cite>{esc(p["journal"])}</cite>'
        if forthcoming:
            line += ", forthcoming"
        else:
            if year:
                line += f", {esc(year)}"
            if p.get("details"):
                line += f', <span class="paper-details">{esc(p["details"])}</span>'
        venue_bits.append(line)
    if p.get("status"):
        venue_bits.append(f'<span class="tag tag-status">{esc(p["status"])}</span>')
    if p.get("note"):
        venue_bits.append(f'<span class="tag tag-note">{esc(p["note"])}</span>')
    venue_html = f'<p class="paper-venue">{" ".join(venue_bits)}</p>' if venue_bits else ""

    links = []
    if url and url != ssrn:
        links.append(f'<a class="paper-link" href="{esc(url)}">Journal</a>')
    if ssrn:
        links.append(f'<a class="paper-link" href="{esc(ssrn)}">SSRN</a>')
    # BibTeX: a button in the links row opens a card holding the entry and a Copy button.
    bib_html = ""
    if bib:
        bib_id = f"bib-{slug(p['title'])}"
        links.append(
            f'<button class="paper-cite" type="button" popovertarget="{bib_id}" '
            f'aria-label="BibTeX citation for {title}">BibTeX</button>'
        )
        bib_html = (
            f'<div class="bib" id="{bib_id}" popover aria-label="BibTeX citation for {title}">'
            '<p class="bib-label">BibTeX</p>'
            f'<p class="bib-title">{title}</p>'
            f'<pre class="bib-entry">{esc(bib)}</pre>'
            '<p class="bib-buttons">'
            '<button class="bib-copy" type="button" hidden>Copy to clipboard</button>'
            f'<button class="bib-close" type="button" popovertarget="{bib_id}" popovertargetaction="hide">Close</button>'
            '<span class="bib-hint">Or click the text to select it all.</span>'
            '</p></div>'
        )

    links_html = f'<p class="paper-links">{"".join(links)}</p>' if links else ""

    abstract_html = ""
    if p.get("abstract"):
        abstract_html = (
            '<details class="abstract"><summary>Abstract</summary>'
            f'<p>{esc(tidy(p["abstract"]))}</p></details>'
        )

    year_label = "Forthcoming" if forthcoming else esc(year)

    return f"""
      <article class="paper" id="{slug(p['title'])}">
        <p class="paper-year">{year_label}</p>
        <div class="paper-body">
          <h3 class="paper-title">{title_html}</h3>
          {authors_html}
          {venue_html}
          <div class="paper-actions">{links_html}{abstract_html}{bib_html}</div>
        </div>
      </article>"""


def render_papers(papers: list[dict], section: str, person: dict, overrides: dict) -> str:
    return "".join(
        render_paper(p, bibtex(p, person, overrides)) for p in papers if p.get("section") == section
    )


# ---------------------------------------------------------- personal links

def render_personal(groups: list[dict]) -> str:
    rows = []
    for g in groups:
        links = ", ".join(
            f'<a href="{esc(link["url"])}">{esc(link["name"])}</a>' for link in g["links"]
        )
        rows.append(
            f'<div class="personal-row"><dt>{esc(g["place"])}</dt><dd>{links}</dd></div>'
        )
    return '<dl class="personal-list">' + "".join(rows) + "</dl>"


# ------------------------------------------------------------------- email

EMAIL_JS = """<script>
  // Assemble the email address in the browser so it is harder for spam robots to harvest.
  document.querySelectorAll('[data-u][data-d]').forEach(function (el) {
    var addr = el.dataset.u + '@' + el.dataset.d;
    el.href = 'mailto:' + addr;
    if (el.hasAttribute('data-show')) { el.textContent = addr; }
  });

  // BibTeX cards: show the Copy button and make it copy the entry.
  document.querySelectorAll('.bib').forEach(function (card) {
    var btn = card.querySelector('.bib-copy'), entry = card.querySelector('.bib-entry');
    var label = btn.textContent;
    function selectAll() {
      var range = document.createRange(); range.selectNodeContents(entry);
      var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(range);
    }
    function say(text) {
      btn.textContent = text;
      setTimeout(function () { btn.textContent = label; }, 2200);
    }
    btn.hidden = false;
    btn.addEventListener('click', function () {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(entry.textContent).then(
          function () { say('Copied'); },
          function () { selectAll(); say('Selected: press Ctrl+C'); });
      } else { selectAll(); say('Selected: press Ctrl+C'); }
    });
  });
</script>"""


def email_link(person: dict, label: str | None = None, cls: str = "") -> str:
    """A link that becomes a real mailto: link once the page loads."""
    user, domain = esc(person["email_user"]), esc(person["email_domain"])
    fallback = esc(person["profile_url"])
    cls_attr = f' class="{cls}"' if cls else ""
    if label:
        return f'<a{cls_attr} href="{fallback}" data-u="{user}" data-d="{domain}">{esc(label)}</a>'
    return (
        f'<a{cls_attr} href="{fallback}" data-u="{user}" data-d="{domain}" data-show>'
        f"{user} [at] {domain}</a>"
    )


# ------------------------------------------------------------------- build

def fill(template: str, context: dict[str, str], name: str) -> str:
    def swap(match: re.Match) -> str:
        key = match.group(1)
        if key not in context:
            sys.exit(f"Template {name} uses an unknown placeholder: {{{{{key}}}}}")
        return context[key]

    return re.sub(r"\{\{\s*([a-z_0-9]+)\s*\}\}", swap, template)


def build() -> None:
    data = tomllib.loads(CONTENT.read_text(encoding="utf-8"))
    local = tomllib.loads(LOCAL.read_text(encoding="utf-8")) if LOCAL.exists() else {}
    site, person = data["site"], data["person"]
    papers, personal = data.get("papers", []), data.get("personal", [])

    today = _dt.date.today()
    asset = "../assets"  # each design lives one folder below the shared assets

    context = {
        "site_title": esc(site["title"]),
        "site_description": esc(site["description"]),
        "name": esc(person["name"]),
        "titles_lines": "<br>".join(esc(t) for t in person["titles"]),
        "title_primary": esc(person["titles"][0]),
        "title_secondary": esc(person["titles"][1]) if len(person["titles"]) > 1 else "",
        "institution": esc(person["institution"]),
        "college": esc(person["college"]),
        "profile_url": esc(person["profile_url"]),
        "interests": esc(tidy(person["interests"])),
        "scholar_url": esc(person["scholar_url"]),
        "cv_url": f'{asset}/files/{esc(person["cv_file"])}',
        "email_shown": email_link(person),
        "email_button": email_link(person, label="Email"),
        "email_js": EMAIL_JS,
        "working_papers": render_papers(papers, "working", person, data.get("bib_names", {})),
        "published_papers": render_papers(papers, "published", person, data.get("bib_names", {})),
        "working_title": SECTION_TITLES["working"],
        "published_title": SECTION_TITLES["published"],
        "personal_list": render_personal(personal),
        "asset": asset,
        "year": str(today.year),
        "updated": today.strftime("%B %Y"),
        "build_id": _dt.datetime.now().strftime("%m%d%H%M%S"),  # makes browsers fetch the newest copy
    }

    # Start from a clean output folder.
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # Shared assets: fonts, images, base stylesheet.
    shutil.copytree(ASSETS, OUT / "assets")

    # The CV: always copy the newest one from where it is kept.
    files = OUT / "assets" / "files"
    files.mkdir(parents=True, exist_ok=True)
    cv_source = Path(local.get("cv_source", ""))
    if cv_source.is_file():
        shutil.copy2(cv_source, files / person["cv_file"])
        print(f"CV copied from {cv_source}")
    else:
        print("WARNING: CV not found; set cv_source in local.toml")

    # Each folder in templates/designs is one design direction.
    designs = sorted(d for d in (TEMPLATES / "designs").iterdir() if d.is_dir())
    for design in designs:
        target = OUT / design.name
        target.mkdir()
        for src in sorted(design.iterdir()):
            if src.suffix == ".html":
                page = fill(src.read_text(encoding="utf-8"), context, f"{design.name}/{src.name}")
                (target / src.name).write_text(page, encoding="utf-8", newline="\n")
            else:
                shutil.copy2(src, target / src.name)
        print(f"built design {design.name}")

    # The side-by-side chooser page.
    chooser = TEMPLATES / "chooser.html"
    if chooser.exists():
        (OUT / "index.html").write_text(
            fill(chooser.read_text(encoding="utf-8"), context, "chooser.html"),
            encoding="utf-8",
            newline="\n",
        )
        print("built chooser page")

    print(f"Done. Output is in {OUT}")


if __name__ == "__main__":
    build()
