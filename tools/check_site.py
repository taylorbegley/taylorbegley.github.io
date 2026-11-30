"""Check the built pages against content/site.toml.

Run from the project folder:   python tools/check_site.py
Confirms that every paper, coauthor, abstract, link, and personal link in
the content file actually appears on the finished site, and that no template
placeholder was left unfilled. With --links it also requests every
external link and reports the response.
"""
from __future__ import annotations

import html
import re
import sys
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"


def tidy(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip()


def page_text(path: Path) -> str:
    return tidy(html.unescape(re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8"))))


def main() -> int:
    data = tomllib.loads((ROOT / "content" / "site.toml").read_text(encoding="utf-8"))
    person, papers, personal = data["person"], data["papers"], data["personal"]

    must_text = [person["name"], *person["titles"], person["institution"], tidy(person["interests"])]
    must_href = [person["scholar_url"]]
    for p in papers:
        must_text += [tidy(p["title"]), tidy(p["abstract"]), *p.get("coauthors", [])]
        must_text += [p[k] for k in ("journal", "details", "status", "note") if p.get(k)]
        must_href += [p[k] for k in ("url", "ssrn") if p.get(k)]
    for g in personal:
        must_text.append(g["place"])
        for link in g["links"]:
            must_text.append(link["name"])
            must_href.append(link["url"])

    problems = 0
    designs = [OUT]   # the finished site
    for design in designs:
        pages = sorted(design.glob("*.html"))
        raw = "".join(p.read_text(encoding="utf-8") for p in pages)
        text = " ".join(page_text(p) for p in pages)
        hrefs = {html.unescape(h) for h in re.findall(r'href="([^"]+)"', raw)}

        missing_text = [t for t in must_text if tidy(t) not in text]
        missing_href = [h for h in must_href if h not in hrefs]
        # a leftover template placeholder looks like {{name}}; BibTeX's {{Title}} braces are not one
        leftovers = re.findall(r"\{\{\s*[a-z_0-9]+\s*\}\}", raw)
        cv_ok = any(h.endswith(person["cv_file"]) for h in hrefs) and (OUT / "files" / person["cv_file"]).is_file()
        email_ok = f'data-u="{person["email_user"]}"' in raw
        bib_ok = raw.count('class="bib-entry"') == len(papers)   # one BibTeX entry per paper

        status = "OK" if not (missing_text or missing_href or leftovers) and cv_ok and email_ok and bib_ok else "PROBLEM"
        print(f"site: {status}  ({len(pages)} page(s), {len(must_text)} text items, {len(must_href)} links checked)")
        for t in missing_text:
            print(f"   missing text: {t[:70]}")
        for h in missing_href:
            print(f"   missing link: {h}")
        for left in leftovers:
            print(f"   unfilled placeholder: {left}")
        if not cv_ok:
            print("   CV link or CV file missing")
        if not email_ok:
            print("   no email link found")
        if not bib_ok:
            print("   BibTeX entries do not match the number of papers")
        problems += status != "OK"

    if "--links" in sys.argv:
        print("\nExternal links:")
        for url in dict.fromkeys(must_href + [person["profile_url"]]):
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    print(f"   {resp.status}  {url}")
            except Exception as exc:  # publishers and SSRN often refuse robots; note and move on
                code = getattr(exc, "code", type(exc).__name__)
                print(f"   {code}  {url}")

    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
