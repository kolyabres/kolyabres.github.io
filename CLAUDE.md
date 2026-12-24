# Rules for this repository

## Keep four places in sync

These describe the same facts and must change together, in the same task:

1. `index.html`: the visible page, its meta tags and its JSON-LD
2. `llms.txt`
3. `sitemap.xml`
4. `README.md` in the separate repository `kolyabres/kolyabres` (the GitHub profile)

`index.html` is the source of truth. After any change to it:

- Copy changes in role, location, services, projects, jobs, results and links to `llms.txt`.
- Copy changes in role, location, services, projects, social links and the booking link to the profile README. It is shorter and needs no job list.
- Keep the JSON-LD equal to the visible text. Do not add FAQ markup: Google no longer uses it, so the questions stay as plain text.
- Set the same date in `dateModified` (JSON-LD), the footer (`Last updated: 24 December 2026`), `Last updated` (`llms.txt`) and `lastmod` (`sitemap.xml`). `dateModified` also needs a time and a time zone, for example `2026-12-24T10:00:00+01:00`, or Google reports it as invalid.
- List every image the page uses in `sitemap.xml`, except `og.png`. List the JPG, not its WebP copies.
- When a project screenshot or the portrait changes, make its WebP copies in `images/` again (800 and 1600 px wide, the portrait 440 and 800 px) with `cwebp -q 80 -resize WIDTH 0`.
- Regenerate `og.png`, `og-uk.png` and `og-pl.png` when the headline, intro or portrait changes.
- Update the translations (see below).

Before pushing, run `python3 scripts/check-sync.py`. It reads the published profile README, so push that repository first. Use `--local PATH` to check an unpublished copy. Do not push this repository while the check fails.

## Translations

`uk/` and `pl/` are built files, so never edit them by hand. After any change to `index.html` or `privacy.html`, add the Ukrainian and Polish texts to `translations.json` and run `python3 scripts/build-translations.py`. It stops when a text has no translation. Reviews stay in the original English. On `/`, Russian browsers must always get the Ukrainian page. Links to `/uk/` and `/pl/` must always show their own language.

## Content rules

- Do not add client names that are not already on the page without asking Mykola.
- Show reviewers as first name and initial only, without company names.
- Quote reviews word for word and mark cuts with "…".
- Do not state facts that are missing from the page or not confirmed by Mykola.

## Privacy page

`privacy.html` must describe what the page really does. Update it in the same task when analytics settings, cookies, fonts or other outside services change. Change its `Last updated` date only when its text changes. Keep the Accept and Decline buttons equal in size and style. A Global Privacy Control signal counts as a decline. Fonts are served from `fonts/`, never from Google Fonts.

## Tracked links

The UTM links are listed in `README.md`. Keep the canonical address, sitemap, JSON-LD and `llms.txt` free of UTM parameters. The profile README uses the GitHub profile link.
