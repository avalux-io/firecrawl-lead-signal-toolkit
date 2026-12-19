#!/usr/bin/env python3
"""Firecrawl lead-signal toolkit — Avalux open source.

Turn a list of prospect websites into a scored lead sheet:
  1. Scrape each site to clean markdown with Firecrawl (no brittle HTML parsing).
  2. Score buying/growth signals that are visible on the page itself
     (hiring, online booking, pricing, multiple locations, contact paths).
  3. Write a CSV a salesperson can actually work from.

Stdlib only. Bring your own Firecrawl key:
    export FIRECRAWL_API_KEY=fc-...
    python3 lead_signal.py prospects.txt -o leads.csv

No key handy? See the scoring work end-to-end on bundled fixtures:
    python3 lead_signal.py --demo -o leads.csv
"""
import argparse, csv, json, os, re, sys, urllib.request

FIRECRAWL_SCRAPE = "https://api.firecrawl.dev/v1/scrape"

# Signal -> (points, patterns). Tune the weights to your ICP; the patterns
# are deliberately plain-text so they work on Firecrawl's markdown output.
SIGNALS = {
    "hiring":           (25, [r"\bwe'?re hiring\b", r"\bcareers\b", r"\bjoin our team\b", r"\bnow hiring\b"]),
    "online_booking":   (20, [r"\bbook (online|now|an appointment)\b", r"\bschedule (a|your) (call|visit|appointment)\b"]),
    "pricing_visible":  (15, [r"\$\s?\d", r"\bpricing\b", r"\bstarting at\b"]),
    "multi_location":   (15, [r"\bour locations\b", r"\b\d+ locations\b", r"\bserving .{0,40} and\b"]),
    "contact_path":     (10, [r"[\w.+-]+@[\w-]+\.[\w.]+", r"\(\d{3}\)\s?\d{3}[-.]\d{4}"]),
    "growth_language":  (15, [r"\bnew location\b", r"\bnow open\b", r"\bexpanding\b", r"\bgrand opening\b"]),
}

DEMO_PAGES = {
    "https://example-hvac.example.com": (
        "# Northside Heating & Cooling\nWe're hiring two service techs — see Careers. "
        "Book online or call (555) 014-2200. Tune-ups starting at $89. "
        "Now open in our second location, serving Riverton and Lakeside. "
        "Email dispatch@example-hvac.example.com."
    ),
    "https://example-static.example.com": (
        "# Smith Consulting\nWe help businesses grow. Contact us to learn more."
    ),
}

def scrape(url, api_key):
    """One Firecrawl scrape -> markdown string. Raises on HTTP/API error."""
    body = json.dumps({"url": url, "formats": ["markdown"]}).encode()
    req = urllib.request.Request(
        FIRECRAWL_SCRAPE, data=body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    if not data.get("success"):
        raise RuntimeError(f"Firecrawl error for {url}: {data.get('error', data)}")
    return data["data"]["markdown"]

def score(markdown):
    hits, total = {}, 0
    text = markdown.lower()
    for name, (points, patterns) in SIGNALS.items():
        found = any(re.search(p, text) for p in patterns)
        hits[name] = points if found else 0
        total += hits[name]
    return total, hits

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("prospects", nargs="?", help="text file, one URL per line")
    ap.add_argument("-o", "--out", default="leads.csv")
    ap.add_argument("--demo", action="store_true", help="run on bundled fixtures, no API key needed")
    args = ap.parse_args()

    if args.demo:
        pages = DEMO_PAGES
    else:
        if not args.prospects:
            ap.error("give a prospects file, or use --demo")
        api_key = os.environ.get("FIRECRAWL_API_KEY")
        if not api_key:
            sys.exit("FIRECRAWL_API_KEY is not set (or run with --demo)")
        urls = [l.strip() for l in open(args.prospects) if l.strip() and not l.startswith("#")]
        pages = {}
        for url in urls:
            try:
                pages[url] = scrape(url, api_key)
            except Exception as e:  # keep going: one dead site shouldn't kill the sheet
                print(f"skip {url}: {e}", file=sys.stderr)

    rows = []
    for url, md in pages.items():
        total, hits = score(md)
        rows.append({"url": url, "score": total, **hits})
    rows.sort(key=lambda r: -r["score"])

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["url", "score", *SIGNALS])
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['score']:3}  {r['url']}")
    print(f"\nwrote {len(rows)} rows to {args.out}")

if __name__ == "__main__":
    main()
