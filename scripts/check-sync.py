#!/usr/bin/env python3
"""Check that the site, its translations, llms.txt, sitemap.xml and the GitHub profile README agree."""
import html
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://kolyabres.github.io/"
PROFILE = "https://api.github.com/repos/kolyabres/kolyabres/contents/README.md"
PROFILE_LINK = SITE + "?utm_source=github&utm_medium=referral&utm_campaign=profile"
BOOKING = "https://calendar.app.google/TPz4eKehrm3MokmG7"

errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def text(markup):
    return html.unescape(re.sub(r"<[^>]+>", "", markup)).strip()


def section(page, name):
    return re.search(rf'<section[^>]*id="{name}".*?</section>', page, re.S)[0]


page = (ROOT / "index.html").read_text()
llms = (ROOT / "llms.txt").read_text()
sitemap = (ROOT / "sitemap.xml").read_text()
if "--local" in sys.argv:
    profile = Path(sys.argv[sys.argv.index("--local") + 1]).read_text()
else:
    request = urllib.request.Request(PROFILE, headers={"Accept": "application/vnd.github.raw"})
    profile = urllib.request.urlopen(request, timeout=20).read().decode()

data = json.loads(re.search(r'ld\+json">(.*?)</script>', page, re.S)[1])
graph = {item["@type"]: item for item in data["@graph"]}

# Dates. Google needs a time and a time zone in dateModified, the other files hold only the date.
modified = graph["ProfilePage"]["dateModified"]
full = re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|[+-]\d\d:\d\d)", modified)
check(full, f"dateModified needs a time and a time zone: {modified}")
dates = {
    "index.html": modified[:10],
    "llms.txt": re.search(r"Last updated: (\S+?)\.?\n", llms)[1],
    **{f"sitemap.xml {n}": d for n, d in enumerate(re.findall(r"<lastmod>(.*?)</lastmod>", sitemap), 1)},
}
shown = re.search(r"Last updated: (\d+ \w+ \d{4})", page)
dates["index.html footer"] = datetime.strptime(shown[1], "%d %B %Y").date().isoformat() if shown else "missing"
check(len(set(dates.values())) == 1, f"dates differ: {dates}")

# Translations
build = [sys.executable, str(ROOT / "scripts/build-translations.py"), "--check"]
result = subprocess.run(build, capture_output=True, text=True)
check(result.returncode == 0, f"translations: {(result.stdout + result.stderr).strip()}")
for lang in ("uk", "pl"):
    check(f"<loc>{SITE}{lang}/</loc>" in sitemap, f"sitemap.xml: missing the {lang} page")
    check(f"({SITE}{lang}/)" in llms, f"llms.txt: missing the {lang} page")
    check((ROOT / f"og-{lang}.png").is_file(), f"missing file og-{lang}.png")

# Services
services = [text(s) for s in re.findall(r"<h3>(.*?)</h3>", section(page, "services"))]
offers = [o["itemOffered"]["name"] for o in graph["Service"]["hasOfferCatalog"]["itemListElement"]]
check(services == offers, f"services in JSON-LD differ: {offers}")
for service in services:
    check(f"- {service}:" in llms, f"llms.txt: missing service {service!r}")
    check(f"- {service}\n" in profile, f"profile README: missing service {service!r}")

# Projects and case studies
projects = section(page, "projects")
for article in re.findall(r"<article.*?</article>", projects, re.S):
    name = text(re.search(r"<h3>(.*?)</h3>", article)[1])
    links = re.findall(r'href="(.*?)"', article)
    for label, target in (("llms.txt", llms), ("profile README", profile)):
        check(name in target, f"{label}: missing project {name!r}")
        for link in links:
            check(link in target, f"{label}: missing link {link}")
for name in re.findall(r"<li><h3>(.*?)</h3>", projects):
    check(f"- {text(name)}" in llms, f"llms.txt: missing case study {text(name)!r}")

# Jobs
for dates_, job in re.findall(r'<li><p class="soft">(.*?)</p><div><h3>(.*?)</h3>', section(page, "experience")):
    check(f"- {text(dates_).replace('–', '-')}: {text(job)}," in llms, f"llms.txt: missing job {text(dates_)} {text(job)!r}")

# Images
used = {SITE + src for src in re.findall(r'<img src="(.*?)"', page)}
listed = set(re.findall(r"<image:loc>(.*?)</image:loc>", sitemap))
check(used == listed, f"sitemap.xml: images differ: {sorted(used ^ listed)}")
for url in used | listed:
    check((ROOT / url.removeprefix(SITE)).is_file(), f"missing file for {url}")

for name in ("index.html", "privacy.html"):
    source = (ROOT / name).read_text()
    local = re.findall(r'(?:href="|url\()/([\w./-]+\.(?:woff2|ico|png|svg))', source)
    local += re.findall(r"/([\w./-]+\.webp) \d+w", source)
    for path in local:
        check((ROOT / path).is_file(), f"{name}: missing file {path}")
    check("fonts.googleapis.com" not in source, f"{name}: must not load Google Fonts, privacy.html says so")

# Links
check(f'rel="canonical" href="{SITE}"' in page, "index.html: wrong canonical address")
check(f"<loc>{SITE}</loc>" in sitemap, "sitemap.xml: wrong page address")
for label, target in (("index.html", page), ("llms.txt", llms), ("profile README", profile)):
    check(BOOKING in target, f"{label}: missing booking link")
social = re.findall(r'href="(.*?)"', re.search(r'<ul id="social".*?</ul>', page, re.S)[0])
check(set(social) == set(graph["Person"]["sameAs"]), "social links in JSON-LD differ from the footer")
for link in social:
    check(f"({link})" in llms, f"llms.txt: missing social link {link}")
    if link != "https://github.com/kolyabres":
        check(f"({link})" in profile, f"profile README: missing social link {link}")
check(PROFILE_LINK in profile, "profile README: missing tracked website link")
for label, target in (("index.html", page), ("llms.txt", llms), ("sitemap.xml", sitemap)):
    check("utm_" not in target, f"{label}: must not contain UTM parameters")

if errors:
    print("Out of sync:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
print("In sync: site, translations, llms.txt, sitemap.xml and profile README")
