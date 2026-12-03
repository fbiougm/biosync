# BIOSYNC 2026 — Student Mobility Explorer

An interactive talk and opportunity browser for the student mobility session at **BIOSYNC 2026** (Fakultas Biologi UGM, Friday 11 Dec 2026, 14:37–14:52).

One page does two jobs:
- **Deck mode:** about 8 slides on mobility program types, funding, eligibility and timing.
- **Explorer mode:** a filterable database of past **outgoing** opportunities (exchange, double degree, short-term programs, internships and more), drawn from [Fakultas Biologi UGM news](https://biologi.ugm.ac.id/category/rilis-berita/) and [OIA UGM](https://oia.ugm.ac.id/).

> The data describes past calls, as a guide to what comes back and when. Always check the official source for current deadlines.

## Status
Planning. See [PRD.md](PRD.md) for scope and milestones and [AGENTS.md](AGENTS.md) for contributor and agent rules.

## Run locally
```bash
python3 scripts/gather.py      # refresh raw posts from the source sites
python3 -m http.server 8000    # then open http://localhost:8000
```

## Data
`data/opportunities.json` holds one entry per program: type, host, country, funding, eligibility and source links. The schema is in PRD §5. Corrections are welcome: every entry must link to its source.

## Contact
General student mobility at UGM: pc.mobility@ugm.ac.id (OIA UGM)
