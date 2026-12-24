#!/usr/bin/env python3
"""Build the Ukrainian and Polish pages from the English ones.

Every English text is a key in translations.json. The build stops when a text has
no translation, so the three versions cannot drift apart.
Run with --check to compare the files on disk without writing them.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://kolyabres.github.io/"
LOCALES = {"uk": "uk_UA", "pl": "pl_PL"}
PAGES = ("index.html", "privacy.html")
ENGLISH_MONTHS = "January February March April May June July August September October November December".split()
MONTHS = {
    "uk": "січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня".split(),
    "pl": "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split(),
}
UPDATED = {"uk": "Оновлено: {} {} {} року", "pl": "Ostatnia aktualizacja: {} {} {}"}

source = json.loads((ROOT / "translations.json").read_text())
KEEP = set(source["keep"])
TEXTS = source["texts"]
used = set()
missing = set()


def translate(text, lang):
    """Translate one text and keep the spaces around it."""
    core = html.unescape(text.strip())
    if not re.search(r"[^\W\d_]", core):
        return text
    date = re.fullmatch(r"Last updated: (\d+) (\w+) (\d{4})", core)
    if date:
        month = MONTHS[lang][ENGLISH_MONTHS.index(date[2])]
        return text.replace(core, UPDATED[lang].format(date[1], month, date[3]))
    if core in KEEP:
        used.add(core)
        return text
    if core not in TEXTS:
        missing.add(core)
        return text
    used.add(core)
    result = html.escape(TEXTS[core][lang], quote=False)
    return text.replace(text.strip(), result)


def translate_data(value, lang, key=""):
    """Translate the structured data. Names of people and companies stay as they are."""
    if isinstance(value, dict):
        return {k: translate_data(v, lang, k) for k, v in value.items()}
    if isinstance(value, list):
        return [translate_data(v, lang, key) for v in value]
    if key == "inLanguage":
        return lang
    if key in ("name", "text", "description", "jobTitle", "serviceType", "areaServed", "addressLocality"):
        return html.unescape(translate(html.escape(value, quote=False), lang))
    if key in ("url", "@id") and value in (SITE, SITE + "#page", SITE + "#services"):
        return value.replace(SITE, f"{SITE}{lang}/")
    return value


def build_data(match, lang):
    data = json.loads(match[1])
    for item in data["@graph"]:
        # The website and the person are the same in every language
        shared = {k: item[k] for k in ("url", "inLanguage") if k in item} if item["@type"] == "WebSite" else {}
        if item["@type"] == "Person":
            shared = {"url": item["url"], "alternateName": item["alternateName"]}
        item.update({**translate_data(item, lang), **shared})
    lines = ",\n".join(json.dumps(item, ensure_ascii=False) for item in data["@graph"])
    return f'<script type="application/ld+json">\n{{"@context":"https://schema.org","@graph":[\n{lines}\n]}}\n</script>'


def build(name, lang):
    page = (ROOT / name).read_text()
    page = page.replace('<html lang="en">', f'<html lang="{lang}">')

    # Addresses
    own = SITE + ("" if name == "index.html" else name)
    page = page.replace(f'rel="canonical" href="{own}"', f'rel="canonical" href="{own.replace(SITE, SITE + lang + "/")}"')
    page = page.replace(f'og:url" content="{SITE}"', f'og:url" content="{SITE}{lang}/"')
    page = page.replace('og:locale" content="en_US"', f'og:locale" content="{LOCALES[lang]}"')
    page = page.replace(f"{SITE}og.png", f"{SITE}og-{lang}.png")
    page = page.replace('href="/privacy.html"', f'href="/{lang}/privacy.html"')
    page = page.replace('href="/#cookie-settings"', f'href="/{lang}/#cookie-settings"')
    page = page.replace('<a href="/">', f'<a href="/{lang}/">')
    page = re.sub(r'(src|href)="(mykola\.jpg|images/)', r'\1="/\2', page)
    page = page.replace(' aria-current="true"', "").replace(f'data-lang="{lang}"', f'data-lang="{lang}" aria-current="true"')

    # Head
    page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', lambda m: build_data(m, lang), page, flags=re.S)
    page = re.sub(r"(<title>)(.*?)(</title>)", lambda m: m[1] + translate(m[2], lang) + m[3], page)
    page = re.sub(
        r'(<meta (?:name="(?:description|author)"|property="(?:og:title|og:description|og:site_name|og:image:alt|profile:first_name|profile:last_name)") content=")(.*?)(">)',
        lambda m: m[1] + translate(m[2], lang) + m[3], page)

    # Body. Reviews stay word for word in English.
    head, body = page.split("<body>")
    out, original = [], False
    for part in re.split(r"(<[^>]+>)", body):
        if part.startswith("<"):
            if 'lang="en"' in part and not part.startswith("<a"):
                original = True
            elif part in ("</blockquote>", "</q>"):
                original = False
            part = re.sub(r'((?:alt|aria-label)=")(.*?)(")', lambda m: m[1] + translate(m[2], lang) + m[3], part)
        elif not original:
            part = translate(part, lang)
        out.append(part)
    return head + "<body>" + "".join(out)


results = {ROOT / lang / name: build(name, lang) for lang in LOCALES for name in PAGES}
if missing:
    print("No translation in translations.json:")
    print("\n".join(f"- {text}" for text in sorted(missing)))
    sys.exit(1)
unused = (KEEP | set(TEXTS)) - used
if unused:
    print("No longer on the page, remove from translations.json:")
    print("\n".join(f"- {text}" for text in sorted(unused)))
    sys.exit(1)
if "--check" in sys.argv:
    old = [str(path.relative_to(ROOT)) for path, page in results.items() if not path.is_file() or path.read_text() != page]
    if old:
        print("Out of date, run python3 scripts/build-translations.py:", ", ".join(old))
        sys.exit(1)
else:
    for path, page in results.items():
        path.parent.mkdir(exist_ok=True)
        path.write_text(page)
    print("Built", ", ".join(str(path.relative_to(ROOT)) for path in results))
