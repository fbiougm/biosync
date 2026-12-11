# PRD — BIOSYNC 2026 Student Mobility Explorer

## 1. Context

- **Event:** BIOSYNC 2026 — *Bridging International Opportunities with Student Networking and Collaboration*, theme "Growing Beyond, Connecting Globally". Organised by Fakultas Biologi UGM.
- **When / where:** Friday 11 Dec 2026, Auditorium Biologi Tropika. ~150 participants, all students of the Faculty of Biology at UGM.
- **This slot:** 14:37–14:52 (15 min), "Sesi student mobility bersama Matin Nuhamunada, S.Si., M.Sc., Ph.D." It comes straight after the 20-minute Q&A with three student speakers:
  1. One Health Winter (short-term program)
  2. Sakura Science and JASSO (short-term program and scholarship)
  3. University of Leeds Double Degree
- **What the slot should do:** give the big picture the student stories don't, meaning *what kinds of programs exist, who pays, who can apply, and where to look*. Repeating the speakers' own programs only briefly is fine.

## 2. Problem

Mobility calls are scattered across faculty news (biologi.ugm.ac.id), OIA UGM (oia.ugm.ac.id) and partner sites, and they vanish once the deadline passes. Students can't easily see the *pattern*: which programs come back every year, when they open, what they cost, and what they require.

## 3. Goal

One web page that is **both the slide deck for the 15-minute talk and a browsable database** students keep using afterwards on their phones.

### Success criteria
- The talk can be given from the page alone (keyboard navigation, readable on a projector).
- During the talk, students can open the same URL on their phones (via a QR code on a slide) and filter opportunities.
- The database has ≥ 30 **outgoing** opportunities from past posts, each with type, funding and eligibility where the source states them.
- Every entry links to its source post. Nothing is invented: unknown fields stay `null`.

### Non-goals
- No live scraping in the browser, accounts, applications or backend.
- Incoming programs (foreign students coming to UGM) are out of scope.
- No deadline guarantees: data describes **past** calls, so the page shows them as "typical timing", not as open calls.

## 4. Users
| User | Need |
|---|---|
| Speaker (presenter) | Clean slides, quick jump to the live explorer, works offline from a laptop |
| Student in audience (S1/S2/S3 Biology) | "What can *I* apply for, with my year, GPA, English score and budget?" |
| Student afterwards / BEM / faculty staff | Bookmark the page and share it. Data is easy to update next year |

## 5. Data

### Sources
1. `https://biologi.ugm.ac.id/wp-json/wp/v2/posts?search=<kw>`: faculty news, including stories from outgoing students
2. `https://oia.ugm.ac.id/wp-json/wp/v2/posts?search=<kw>`: university-wide calls and reports

Keywords: `exchange`, `summer school`, `winter school`, `student mobility`, `IISMA`, `double degree`, `joint degree`, `internship`, `short course`, `scholarship`, `beasiswa`, `pertukaran`, `Sakura Science`, `JASSO`, `credit transfer`, `research visit`.

Only posts about **UGM students going abroad** (or to an international program) are kept. Posts about MoUs, incoming visitors and research-only news are discarded.

### File: `data/opportunities.json`
A JSON array, one object per opportunity (a program, not a post; several posts may support one entry):

```json
{
  "id": "sakura-science",
  "name": "Sakura Science Exchange Program",
  "type": "short-term",            // short-term | exchange | double-degree | internship | research | conference | scholarship
  "host": "JST / various Japanese universities",
  "country": "Japan",
  "duration": "1–3 weeks",
  "typical_timing": "Call ~Mar, travel ~Jul",
  "opens": "2026-11-01",           // latest call's opening date (ISO), or null
  "deadline": "2027-02-01",        // latest call's first deadline a UGM student must meet, e.g. the UGM internal form (ISO); "rolling" if the source says applications are open all year; or null
  "funding": "full",               // full | partial | self | null
  "funding_detail": "Flights, accommodation, per diem covered by JST",
  "eligibility": {
    "level": ["S1", "S2"],         // S1 | S2 | S3
    "min_gpa": null,
    "language": "English (no score stated)",
    "other": "Nominated by host lab"
  },
  "scheme": "OIA UGM",             // who runs the selection: OIA UGM | Faculty | Kemdikbud (IISMA) | External
  "apply_url": null,               // official application page or form, as linked from a source; null if none
  "years_seen": [2024, 2025],
  "sources": [{"title": "…", "url": "https://…", "date": "2025-08-01"}]
}
```

Rules: values are copied or summarised from the source, never guessed. Missing fields are `null`. Dates are ISO `YYYY-MM-DD`.

### Gathering
`scripts/gather.py` (standard library only) pulls posts for each keyword from both APIs and writes raw hits to `data/raw_posts.json`. Hits are deduplicated by URL. Turning posts into `opportunities.json` entries is done **by hand or with an agent, then reviewed**, because eligibility and funding are written in free-text Indonesian or English.

## 6. Product: the page

Static Astro site (built by GitHub Actions, served by GitHub Pages). The home page is the explorer, headed by a world map with routes from UGM to each host country; the talk is at `/talk/`. Both are built from `data/opportunities.json`.

### Talk (`/talk/`, ~15 min, 8 slides)
1. Title: "Growing Beyond: Mobility Opportunities for Biology Students" plus a QR code to the page
2. Why mobility (1 slide, no essay)
3. The menu: program types (short-term / exchange / double degree / internship & research / conference), with typical duration and cost. Numbers come from the database
4. Who pays: funding sources (IISMA, OIA UGM, host-funded such as Sakura Science/JASSO, faculty, self-funded)
5. Am I eligible? Common requirements: GPA, English test (IELTS/TOEFL), semester, letters
6. Calendar: when calls usually open, by month, taken from `typical_timing` / source dates
7. **Live explorer:** QR code and a link to the home page
8. How to start: where to watch (OIA, faculty news, Instagram), contacts (`pc.mobility@ugm.ac.id`), a 3-step plan for this semester

Navigation: ← / → / space, Home / End, slide counter, `#sN` in the URL, `E` opens the explorer.

### Explorer (home page, `/`)
- Cards or a table of opportunities
- Filters: type, funding, level (S1/S2/S3), country, plus a text search
- "Am I eligible?" quick filter: pick your level, and optionally say whether you have an English score
- Each card shows the name, host and country, duration, funding badge, eligibility summary and source links
- Mobile-first: usable on a phone in the auditorium

### Language
Slides and UI in English with Indonesian terms where students know them better (e.g. *beasiswa*). Can be revisited.

## 7. Milestones
| # | Deliverable | Target |
|---|---|---|
| M1 | PRD, AGENTS.md, README | 3 Dec |
| M2 | `scripts/gather.py`, `data/raw_posts.json` | 4 Dec |
| M3 | Curated `data/opportunities.json` (≥ 30 entries), reviewed by speaker | 6 Dec |
| M4 | `index.html` deck + explorer | 8 Dec |
| M5 | Hosted URL + QR, dry run on projector and phone | 10 Dec |
| — | Talk | 11 Dec, 14:37 |

## 8. Decisions (were open questions)
1. **Hosting:** GitHub Pages from the public repo, built with Astro by GitHub Actions. The QR code points at the site root (the explorer).
2. **Talk language:** English.
3. **Programs outside the two sources:** included. Host websites (e.g. KAUST, OIST, Amgen Scholars) count as sources; the OIA Biology Notion page is gathered too.
4. **Branding:** UGM logo is allowed on slides.
