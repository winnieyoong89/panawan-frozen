#!/usr/bin/env python3
"""Package the site for Hostinger.

Builds website/ (src/build.py), copies it to hostinger-upload/public_html/ without the
git files, adds .htaccess, robots.txt and sitemap.xml from src/hosting/, removes the
draft noindex tag (404 keeps its own noindex), checks every local link, then zips it.

Run from the Panawan folder:  python3 src/package.py
"""
import re, shutil, subprocess, sys, zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE, HOSTING = ROOT / "website", ROOT / "src" / "hosting"
UP = ROOT / "hostinger-upload"
PUB, ZIP = UP / "public_html", UP / "panawanfrozen-website.zip"

subprocess.run([sys.executable, str(ROOT / "src" / "build.py")], check=True, stdout=subprocess.DEVNULL)

shutil.rmtree(PUB, ignore_errors=True)
shutil.copytree(SITE, PUB, ignore=shutil.ignore_patterns(".git", ".gitignore", ".DS_Store"))
for name in (".htaccess", "robots.txt", "sitemap.xml"):
    shutil.copy2(HOSTING / name, PUB / name)

sm = PUB / "sitemap.xml"
sm.write_text(re.sub(r"<lastmod>[0-9-]*</lastmod>", f"<lastmod>{date.today()}</lastmod>", sm.read_text()))

pages = sorted(PUB.rglob("*.html"))
for p in pages:
    if p.name == "404.html":
        continue
    s = p.read_text()
    s = re.sub(r'\n[ \t]*<!--[^>]*?noindex[^>]*?-->', "", s, flags=re.I)
    s = re.sub(r'\n[ \t]*<meta name="robots" content="noindex, nofollow">', "", s)
    p.write_text(s)

# Checks: no noindex outside 404, every local link and #anchor resolves.
problems = []
ids = {p: set(re.findall(r'id="([^"]+)"', p.read_text())) for p in pages}
def target(u):
    u = u.split("#")[0].split("?")[0]
    return PUB / (u.lstrip("/") + ("index.html" if u.endswith("/") else ""))
for p in pages:
    s = p.read_text()
    if p.name != "404.html" and "noindex" in s:
        problems.append(f"{p.relative_to(PUB)}: still has noindex")
    urls = re.findall(r'(?:href|src)="(/[^"]*)"', s)
    urls += [x.strip().split()[0] for v in re.findall(r'srcset="([^"]+)"', s) for x in v.split(",")]
    for u in urls:
        if not u.startswith("/"):
            continue
        t = target(u)
        if not t.exists():
            problems.append(f"{p.relative_to(PUB)}: missing {u}")
        elif "#" in u and t.suffix == ".html" and u.split("#")[1] not in ids.get(t, set()):
            problems.append(f"{p.relative_to(PUB)}: missing anchor {u}")
if problems:
    sys.exit("Not packaged:\n  " + "\n  ".join(problems))

ZIP.unlink(missing_ok=True)
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(PUB.rglob("*")):
        z.write(f, f.relative_to(PUB))
print(f"OK: {len(pages)} pages, {sum(1 for f in PUB.rglob('*') if f.is_file())} files -> {ZIP.relative_to(ROOT)} "
      f"({ZIP.stat().st_size / 1e6:.1f} MB)")
