# kolyabres.github.io

Personal website of Mykola Breslavskyi: https://kolyabres.github.io

It is one static page in English, Ukrainian and Polish. Every push to `main` publishes it through GitHub Pages.

## Languages

| Address | Language |
|---|---|
| `/` | English |
| `/uk/` | Ukrainian |
| `/pl/` | Polish |

A script at the top of `index.html` picks the language for visitors to `/`, in this order:

1. The language chosen with the EN, UA, PL switcher, kept in the browser.
2. The main browser language: Ukrainian or Polish. Russian always gets Ukrainian.
3. The time zone: Poland gets Polish, Ukraine gets Ukrainian. If another browser language is Ukrainian, Polish or Russian, it decides instead.
4. English.

Links to `/uk/` and `/pl/` always show their own language, for every visitor. UTM parameters and anchors are kept.

Do not edit the files in `uk/` and `pl/`. Change `index.html` or `privacy.html`, add the translations to `translations.json`, then run:

```bash
python3 scripts/build-translations.py
```

Client reviews stay in the original English.

## Tracked links

Use the matching link in each place, so analytics can tell where a visitor came from. All values are lowercase.

### Profiles

| Place | Link |
|---|---|
| X profile | `https://kolyabres.github.io/?utm_source=x&utm_medium=social&utm_campaign=profile` |
| Instagram profile | `https://kolyabres.github.io/?utm_source=instagram&utm_medium=social&utm_campaign=profile` |
| Telegram profile | `https://kolyabres.github.io/?utm_source=telegram&utm_medium=social&utm_campaign=profile` |
| Telegram channel | `https://kolyabres.github.io/?utm_source=telegram&utm_medium=social&utm_campaign=channel` |
| LinkedIn profile | `https://kolyabres.github.io/?utm_source=linkedin&utm_medium=social&utm_campaign=profile` |
| GitHub profile | `https://kolyabres.github.io/?utm_source=github&utm_medium=referral&utm_campaign=profile` |
| Hubstaff profile | `https://kolyabres.github.io/?utm_source=hubstaff&utm_medium=referral&utm_campaign=profile` |

### Posts

| Place | Link |
|---|---|
| X post | `https://kolyabres.github.io/?utm_source=x&utm_medium=social&utm_campaign=post` |
| LinkedIn post | `https://kolyabres.github.io/?utm_source=linkedin&utm_medium=social&utm_campaign=post` |

To tell posts apart, add a short topic at the end, for example `&utm_content=two-exits`.

To open a section, put its anchor after the parameters, for example `?utm_source=x&utm_medium=social&utm_campaign=post#reviews`. The sections are `#projects`, `#services`, `#reviews`, `#experience`, `#faq` and `#contact`.

The page has a canonical address, so search engines treat all these links as one page.

## Analytics

The page reports visits and clicks to the PostHog project `kolyabres.github.io` (EU servers) with session recording off. Visits are counted without cookies unless the visitor accepts them in the banner. A Global Privacy Control signal counts as a decline. The choice can be changed with "Cookie settings" at the bottom of the page. `privacy.html` describes all of this. The code runs only on `kolyabres.github.io`, so local previews are not counted. Cookieless tracking must stay enabled in the PostHog project settings, or PostHog discards the events.

## Files

| File | Purpose |
|---|---|
| `index.html` | The page, its styles and its structured data |
| `privacy.html` | Privacy page, linked from the banner and the footer |
| `llms.txt` | Plain-text summary for AI assistants |
| `sitemap.xml`, `robots.txt` | Search engine files |
| `translations.json` | Ukrainian and Polish texts |
| `uk/`, `pl/` | Translated pages, built by the script |
| `og.png`, `og-uk.png`, `og-pl.png` | Preview images for shared links |
| `images/`, `mykola.jpg` | Project screenshots and portrait, with smaller WebP copies |
| `fonts/` | Geist font and its licence |
| `favicon.svg`, `favicon.ico`, `icon-192.png`, `apple-touch-icon.png` | Website icons |
| `scripts/build-translations.py` | Builds the translated pages |
| `scripts/check-sync.py` | Checks that the public texts agree |
| `CLAUDE.md` | Rules for editing, including what must stay in sync |

## Keeping the texts in sync

The site, `llms.txt`, `sitemap.xml` and the [GitHub profile README](https://github.com/kolyabres/kolyabres) describe the same person. Change them together, then run:

```bash
python3 scripts/check-sync.py
```
