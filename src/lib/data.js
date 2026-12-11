import raw from "../../data/opportunities.json";
import land from "../../data/landscapes.json";

export const TYPES = {
  "short-term": "Short-term / summer",
  exchange: "Exchange semester",
  "double-degree": "Double degree",
  internship: "Internship",
  research: "Research stay",
  conference: "Conference / competition",
  scholarship: "Degree scholarship",
};
export const FUND = { full: "Fully funded", partial: "Partly funded", self: "Self-funded", none: "Funding not stated" };
export const fundKey = (e) => e.funding || "none";

// Host city per country, [lon, lat]; the map draws routes to these points.
export const CITY = {
  "Saudi Arabia": ["Thuwal", 39.1, 22.3], Austria: ["Vienna", 16.37, 48.21], Japan: ["Tokyo", 139.69, 35.69],
  Singapore: ["Singapore", 103.82, 1.35], China: ["Beijing", 116.4, 39.9], India: ["Hyderabad", 78.49, 17.39],
  Australia: ["Canberra", 149.13, -35.28], "United Kingdom": ["London", -0.13, 51.5], Taiwan: ["Taipei", 121.56, 25.03],
  Malaysia: ["Kuala Lumpur", 101.69, 3.14], Thailand: ["Bangkok", 100.5, 13.75], France: ["Paris", 2.35, 48.86],
  Germany: ["Berlin", 13.4, 52.52], Egypt: ["Cairo", 31.24, 30.04], Netherlands: ["Amsterdam", 4.9, 52.37],
  Chile: ["Santiago", -70.67, -33.45], Canada: ["Vancouver", -123.12, 49.28],
  "South Korea": ["Jeonju", 127.15, 35.82],
};
export const UGM = [110.38, -7.77];

// Flag code and cover photo per country (data/landscapes.json, Commons photo URLs from scripts/landscapes.py).
export const LAND = land;

const latest = (e) => e.sources.map((s) => s.date || "").sort().pop() || "";
export const programs = [...raw].sort((a, b) => latest(b).localeCompare(latest(a)));

const MON = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
const pad = (n) => String(n).padStart(2, "0");
// ISO dates mentioned in typical_timing ("2027-02-01" or "1 Feb 2027"); the browser keeps the future ones.
export function datesIn(text) {
  if (!text) return [];
  const out = [...text.matchAll(/(\d{4})-(\d{2})-(\d{2})/g)].map((m) => m[0]);
  for (const m of text.matchAll(/(\d{1,2})\s+([A-Za-z]{3})[a-z]*\.?\s+(\d{4})/g)) {
    const mo = MON[m[2].toLowerCase()];
    if (mo) out.push(`${m[3]}-${pad(mo)}-${pad(+m[1])}`);
  }
  return [...new Set(out)].sort();
}

export const countries = (() => {
  const m = new Map();
  for (const e of programs) if (e.country) m.set(e.country, (m.get(e.country) || 0) + 1);
  return [...m].sort((a, b) => b[1] - a[1]);
})();

export const stats = {
  programs: programs.length,
  countries: countries.length,
  full: programs.filter((e) => e.funding === "full").length,
  level: (l) => programs.filter((e) => e.eligibility.level.includes(l)).length,
};

// open | closed | unknown on a YYYY-MM-DD day; the page recomputes this in the browser with today's date.
export const status = (e, day) => (!e.deadline ? "unknown" : e.deadline === "rolling" ? "open" : e.deadline < day || (e.opens && e.opens > day) ? "closed" : "open");
export const STATUS = { open: "Open", closed: "Closed", unknown: "Status unknown" };

export const safeUrl = (u) => (/^https?:\/\//i.test(u || "") ? u : null);
