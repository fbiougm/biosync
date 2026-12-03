#!/usr/bin/env python3
"""Pull candidate mobility posts into data/raw_posts.json (input for curation, not used by the page).

Sources: WordPress REST search on biologi.ugm.ac.id and oia.ugm.ac.id, plus the public
OIA Biology Notion page. Standard library only.
"""
import html, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "biosync-gather/1.0", "content-type": "application/json"}
WP_SITES = ["https://biologi.ugm.ac.id", "https://oia.ugm.ac.id"]
KEYWORDS = ["exchange", "summer school", "winter school", "student mobility", "IISMA", "double degree",
            "joint degree", "internship", "short course", "scholarship", "beasiswa", "pertukaran",
            "Sakura Science", "JASSO", "credit transfer", "research visit", "summer course"]
# biologi.ugm.ac.id times out on pages of 50+, so fetch small pages.
# shortcut: only the newest PER_PAGE*PAGES hits per keyword per site, raise PAGES if older years are needed
PER_PAGE, PAGES = 20, 5
NOTION = "https://oiabiologyugm.notion.site/api/v3"
# Public collections on the OIA Biology Updates page: (collection id, view id). Internal dashboard is skipped on purpose.
NOTION_COLLECTIONS = {
    "Upcoming Agenda": ("33c26266-2fb8-80dd-9e36-000be40ca488", "33c26266-2fb8-808c-9492-000c688fdb76"),
    "Joint Degree/Double Degree": ("33c26266-2fb8-801e-8c12-000bac35aa11", "33c26266-2fb8-80cd-914c-000cb30a8153"),
    "Exchange Program": ("33d26266-2fb8-805e-b89f-000bd578f7a1", "33d26266-2fb8-804c-ad2d-000c1280072b"),
    "Annual Agenda": ("33d26266-2fb8-80f1-8913-000b972f4af9", "33d26266-2fb8-80e1-9659-000c6c7c3c73"),
}


def get(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def search(site, kw):
    hits = []
    for page in range(1, PAGES + 1):
        q = urllib.parse.urlencode({"search": kw, "per_page": PER_PAGE, "page": page, "_fields": "link,date,title,content"})
        try:
            batch = get(f"{site}/wp-json/wp/v2/posts?{q}")
        except urllib.error.HTTPError as e:  # WordPress answers 400 past the last page
            if e.code == 400 and page > 1:
                break
            raise
        hits += batch
        if len(batch) < PER_PAGE:
            break
        time.sleep(0.5)
    return hits


def wordpress(sites=WP_SITES, keywords=KEYWORDS):
    posts = {}
    for site in sites:
        for kw in keywords:
            try:
                hits = search(site, kw)
            except Exception as e:  # one failed keyword should not lose the rest
                print(f"WARN {site} {kw!r}: {e}", file=sys.stderr)
                continue
            for p in hits:
                rec = posts.setdefault(p["link"], {"source": site, "url": p["link"], "date": p["date"][:10],
                                                   "title": clean(p["title"]["rendered"]),
                                                   "text": clean(p["content"]["rendered"])[:4000], "keywords": []})
                rec["keywords"].append(kw)
            print(f"{site} {kw!r}: {len(hits)}", file=sys.stderr)
            time.sleep(0.5)
    return list(posts.values())


def notion_val(rec):
    v = rec.get("value", {})
    return v.get("value", v)


def notion_text(t):
    return "".join(str(x[0]) for x in t or [])


def notion():
    out = []
    for cname, (cid, vid) in NOTION_COLLECTIONS.items():
        q = get(f"{NOTION}/queryCollection", {"collection": {"id": cid}, "collectionView": {"id": vid},
                "loader": {"type": "reducer", "reducers": {"r": {"type": "results", "limit": 500}},
                           "searchQuery": "", "userTimeZone": "Asia/Jakarta"}})
        for pid in q["result"]["reducerResults"]["r"]["blockIds"]:
            blocks = get(f"{NOTION}/loadCachedPageChunk", {"page": {"id": pid}, "limit": 300,
                         "cursor": {"stack": []}, "chunkNumber": 0, "verticalColumns": False})["recordMap"]["block"]
            root = notion_val(blocks[pid])
            lines = []

            def walk(i):
                b = notion_val(blocks.get(i, {}))
                t = notion_text(b.get("properties", {}).get("title"))
                if t.strip():
                    lines.append(t)
                for c in b.get("content", []):
                    walk(c)
            for c in root.get("content", []):
                walk(c)
            props = {k: v for k, v in root.get("properties", {}).items() if k != "title"}
            out.append({"source": f"notion:{cname}", "url": f"https://oiabiologyugm.notion.site/{pid.replace('-', '')}",
                        "date": None, "title": notion_text(root.get("properties", {}).get("title")).strip(),
                        "text": "\n".join(lines), "properties": props})
            time.sleep(0.5)
        print(f"notion {cname}: {len(out)} total", file=sys.stderr)
    return out


if __name__ == "__main__":
    posts = notion() + wordpress()
    path = Path(__file__).resolve().parent.parent / "data" / "raw_posts.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(posts, ensure_ascii=False, indent=1))
    assert posts and all(p["url"] and p["title"] is not None for p in posts)
    print(f"wrote {len(posts)} posts to {path}", file=sys.stderr)
