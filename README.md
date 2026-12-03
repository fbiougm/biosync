# BIOSYNC 2026 — Student Mobility Explorer

An interactive talk and opportunity browser for the student mobility session at **BIOSYNC 2026** (Fakultas Biologi UGM, Friday 11 Dec 2026, 14:37–14:52).

Live at **https://fbiougm.github.io/biosync/**. The site does two jobs:
- **Explorer (home page):** a route map from UGM to every host country, then a filterable database of past **outgoing** opportunities (exchange, double degree, short-term programs, internships and more), drawn from [Fakultas Biologi UGM news](https://biologi.ugm.ac.id/category/rilis-berita/), [OIA UGM](https://oia.ugm.ac.id/), the OIA Biology Notion page and host-university sites.
- **Talk (`/talk/`):** 8 slides on program types, funding, eligibility and dates, built from the same data.

> The data describes past calls, as a guide to what comes back and when. Always check the official source for current deadlines.

## Status
Live, with 44 curated programs (posts from 2022 onward); the data is awaiting the speaker's review before the talk. See [PRD.md](PRD.md) for scope and milestones and [AGENTS.md](AGENTS.md) for contributor and agent rules.

## Run locally
```bash
python3 scripts/gather.py      # refresh raw posts from the source sites
npm ci
npm run dev                    # then open http://localhost:4321/biosync/
```

## Data
`data/opportunities.json` holds one entry per program: type, host, country, funding, eligibility and source links. The schema is in PRD §5. Corrections are welcome: every entry must link to its source.

## Contact
General student mobility at UGM: pc.mobility@ugm.ac.id (OIA UGM)
