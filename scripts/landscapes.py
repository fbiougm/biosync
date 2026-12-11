#!/usr/bin/env python3
"""Pick one landscape photo per host country from Wikimedia Commons (the page hotlinks it).

Reads data/landscapes.json ({country: {iso, place}}), takes the lead image of each place's
English Wikipedia article, keeps only files hosted on Wikimedia Commons (freely licensed),
and writes img (a 960px Commons thumbnail URL), credit and page back into the JSON. Standard library only. Re-run to refresh;
pass country names to redo only those.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/landscapes.json"
UA = {"User-Agent": "biosync-landscapes/1.0"}


def fetch(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1: raise
            time.sleep(int(e.headers.get("Retry-After") or 30))


def api(host, **q):
    return json.loads(fetch(f"https://{host}/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", **q})))


def main():
    land = json.loads(DATA.read_text())
    todo = {c: v for c, v in land.items() if not sys.argv[1:] or c in sys.argv[1:]}
    q = api("en.wikipedia.org", redirects=1, prop="pageimages", piprop="name", titles="|".join(v["place"] for v in todo.values()))["query"]
    alias = {r["from"]: r["to"] for r in q.get("normalized", []) + q.get("redirects", [])}
    lead = {p["title"]: p.get("pageimage") for p in q["pages"].values()}
    files = {c: lead.get(alias.get(v["place"], v["place"])) for c, v in todo.items()}
    q = api("commons.wikimedia.org", prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960,
            titles="|".join("File:" + f for f in files.values() if f))["query"]
    alias = {r["from"]: r["to"] for r in q.get("normalized", [])}
    info = {p["title"]: (p.get("imageinfo") or [None])[0] for p in q["pages"].values()}
    for c, f in files.items():
        ii = f and info.get(alias.get("File:" + f, "File:" + f))
        if not ii:  # no lead image, or a non-free file kept only on en.wikipedia
            print(f"skip {c}: no Commons image for {todo[c]['place']}", file=sys.stderr); continue
        md = ii["extmetadata"]
        artist = " ".join(re.sub(r"<[^>]+>", " ", md.get("Artist", {}).get("value", "")).split()) or "Unknown"
        lic = md.get("LicenseShortName", {}).get("value", "")
        land[c].update(img=ii["thumburl"], credit=f"{artist}, {lic}".strip(", "), page=ii["descriptionurl"])
        print(f"{c}: {f} ({land[c]['credit']})")
    DATA.write_text(json.dumps(land, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
