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
- Keep the JSON-LD equal to the visible text, including every question and answer.
- Set the same date in `dateModified` (JSON-LD), `Last updated` (`llms.txt`) and `lastmod` (`sitemap.xml`).
- List every image the page uses in `sitemap.xml`, except `og.png`.
- Regenerate `og.png` when the headline, intro or portrait changes.

Before pushing, run `python3 scripts/check-sync.py`. It reads the published profile README, so push that repository first. Use `--local PATH` to check an unpublished copy. Do not push this repository while the check fails.

## Content rules

- Do not add client names that are not already on the page without asking Mykola.
- Show reviewers as first name and initial only, without company names.
- Quote reviews word for word and mark cuts with "…".
- Do not state facts that are missing from the page or not confirmed by Mykola.

## Privacy page

`privacy.html` must describe what the page really does. Update it in the same task when analytics settings, cookies, fonts or other outside services change. Keep the Accept and Decline buttons equal in size and style.

## Tracked links

The UTM links are listed in `README.md`. Keep the canonical address, sitemap, JSON-LD and `llms.txt` free of UTM parameters. The profile README uses the GitHub profile link.
