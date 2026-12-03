# Pulso

**What happened in tech today, ranked and explained.**
A free page for people who work in tech but can't keep up with it: every 3 hours it reads 74
public sources, picks the stories that matter most, and explains each one in a line.

🔗 **Live:** `https://<your-user>.github.io/<repo>/` · 📡 **RSS:** `/feed.xml`

![Pulso](docs/screenshot.jpg)

## The problem

Keeping up with tech means checking Hacker News, arXiv, GitHub, hardware sites, AI blogs and
the markets. Newsletters that bundle it are either paid or thin, and they assume you already
know every model, chip and startup name. Pulso is built for the person who doesn't.

## What it does

- **The essentials.** 15 stories of the last 24 hours, most important first, at most 4 per section, 1 paper and 1 release,
  so one busy topic can't fill the page. Everything else (~300 a day) is one click away.
- **A line of context per story.** "What it is and why it matters", written by a free AI model,
  labelled *AI context*. When there is none, the source's own summary is shown instead.
- **Trending names, defined.** The names rising in the news (Nvidia, RTX 5090, Starlink…) with a
  one-line definition from a built-in glossary, or from the AI when the name is new.
- **A ticker** of the latest headlines, sections and kinds (launch, paper, release, news) to
  filter by, search, and a "You stopped here" marker from your last visit.
- **Duplicates merged.** The same story from five outlets is one entry with "5 outlets".
- **A weekly email.** Every Monday the 10 stories of the week, explained, for people who won't
  remember to come back. Subscribe on the page; it's sent automatically with Buttondown.

## How it works

```
                  every 3 h (GitHub Actions, free)
                              │
   ┌──────────────────────────▼──────────────────────────┐
   │ fetch.py                                             │
   │  1. fetch 74 sources in parallel                     │  RSS/Atom · HN Algolia API
   │  2. normalise (date, summary, URL)                   │  Hugging Face Daily Papers · arXiv
   │  3. drop noise (deals, stock tips, games)            │  GitHub Releases · Product Hunt
   │  4. merge duplicates (URL + title similarity)        │  Google News (allowlisted outlets)
   │  5. classify: 9 sections, 4 kinds                    │
   │  6. rank, trending names, glossary                   │
   │  7. context.py: AI "why it matters" lines (Groq)     │  optional, free tier
   └──────────────┬───────────────────────┬───────────────┘
                  ▼                       ▼
            site/data.json          site/feed.xml
                  │   (72 h history, restored from the live site each run)
                  ▼
   site/index.html ──► GitHub Pages (static, no server, 0 €)
```

| Decision | Why |
|---|---|
| Python standard library only | Starts in seconds in CI and can't break on a dependency update |
| Public RSS and APIs, no HTML scraping | Stable, allowed, and doesn't break when a site redesigns |
| Keyword classifier with weights, negative words and a confidence threshold | Free, deterministic and unit-tested; when unsure it says "Other" instead of guessing |
| Rank by topic, weighing each outlet from 1 to 5 (`rank.py`) | Reuters or the BBC count more than a niche site; the weights are shown in Sources |
| AI context cached per story, max 60 per run | Stays inside a free quota; each story is summarised once |
| History restored from the published site, not committed | The repo doesn't grow by 400 KB every 3 hours |
| Static page reading one JSON file | Free hosting, instant load, nothing to maintain |

## Known limits

- **Ranking is a judgement.** Outlet weights and the words that raise or lower a story are
  editorial choices. Topics are grouped by shared words, so some can still be split or joined wrongly.
- **The classifier makes mistakes.** It is keyword based. Low-confidence stories go to "Other";
  some real tech stories end up there too.
- **AI context can be wrong.** It is generated from the headline and summary only, labelled on the
  page, and limited to ~60 new stories per run, so not every story has it.
- **Some duplicates slip through.** The same story told with different names ("AWS launches
  Quick Docs" / "Amazon unveils word processor") isn't always merged.
- **Weekends are thin.** Many sources (and arXiv) publish little on Saturday and Sunday.
- **English only.** Non-English headlines are filtered out with a simple word heuristic, so a few English ones with Spanish names may be dropped too.

## Run it locally

```bash
python fetch.py                                  # builds site/data.json
python -m http.server 8765 --directory site      # open http://localhost:8765
python -m unittest discover tests -v             # tests, no network needed
# optional AI context: set GROQ_API_KEY before running fetch.py
```

## Publish it (free)

1. Push the repo to GitHub (public, so Actions and Pages are free).
2. **Settings → Pages → Source: GitHub Actions**.
3. Optional, AI context: create a free API key at [console.groq.com](https://console.groq.com)
   (no card) and add it under **Settings → Secrets and variables → Actions** as `GROQ_API_KEY`.
4. Optional, visit counter: create a free [GoatCounter](https://www.goatcounter.com) site and add
   its code as a repository **variable** `GOATCOUNTER_CODE` (e.g. `pulso` for pulso.goatcounter.com).
5. Optional, weekly email: create a free [Buttondown](https://buttondown.com) account (free up
   to 100 subscribers). Add your Buttondown username as the repository **variable**
   `BUTTONDOWN_USER` (this shows the subscribe forms) and your API key from
   buttondown.com/requests as the **secret** `BUTTONDOWN_API_KEY`. Test it with
   **Actions → Weekly email → Run workflow** (without "send" it only builds the preview).
6. **Actions → Update news → Run workflow**.

From then on it runs every 3 hours: tests, restore history, fetch, classify, add context, deploy.
GitHub skips many cron runs, so each update schedules the next one (`next.yml`). This needs an
environment called `update-timer` with a 175-minute wait timer (Settings → Environments); cron is only the backup.
If a run fails, GitHub emails you; the page footer lists any source that didn't answer.

## Customise

Everything is in [`sources.py`](sources.py): sources, followed repos, keywords and negative
words per section, and the block list. Definitions for trending names live in
[`glossary.py`](glossary.py). The link-preview image is generated with `python scripts/make_og.py`
(needs Pillow).

## Stack

Python 3.12 (stdlib) · HTML, CSS and JS without frameworks · GitHub Actions · GitHub Pages ·
Groq free tier (optional) · Buttondown (optional) · 45 unit tests
