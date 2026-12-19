# firecrawl-lead-signal-toolkit

> Open-source scaffolding from [Avalux](https://avalux.io). Point it at a list of
> prospect websites; it scrapes each one to clean markdown with
> [Firecrawl](https://firecrawl.link/eli-agbodovie), scores the growth signals
> visible on the page, and writes a lead sheet sorted by score. Part of the
> [avalux-io open-source library](https://github.com/avalux-io/avalux-open-source).

## Why this exists

Every outbound team rebuilds the same first step: open a prospect's website,
squint at it, and decide whether this business is growing, hiring, taking
bookings, and reachable — or a static brochure. Done by hand that's five
minutes a site. Done with a raw HTML scraper it's a maintenance treadmill,
because every site's markup is different and breaks differently.

Firecrawl removes the brittle part: one API call returns the page as clean
markdown, and markdown is easy to score with plain, auditable rules. At Avalux
we use this pattern as the front door of lead-signal pipelines — scrape,
score, then enrich only the prospects that clear the bar, instead of paying
to enrich everybody.

## What's in the box

- `lead_signal.py` — stdlib-only Python, no dependencies to install.
  - Scrapes each URL via the Firecrawl API (`/v1/scrape`, markdown format).
  - Scores six signals: **hiring** (25), **online booking** (20),
    **pricing visible** (15), **multi-location** (15), **growth language**
    (15), **contact path** (10). Weights are one dict at the top of the file —
    tune them to your ICP.
  - Writes `leads.csv`, highest score first, one column per signal so a rep
    can see *why* a prospect ranked where it did.
  - One dead site never kills the run; failures are reported and skipped.

## Run it

```bash
export FIRECRAWL_API_KEY=fc-...
printf 'https://prospect-one.example.com\nhttps://prospect-two.example.com\n' > prospects.txt
python3 lead_signal.py prospects.txt -o leads.csv
```

No key handy? The scoring runs end-to-end on bundled fixtures:

```bash
python3 lead_signal.py --demo -o leads.csv
# 100  https://example-hvac.example.com
#   0  https://example-static.example.com
```

## Where it fits

This is the signal layer, not the whole pipeline. The natural next steps —
enrichment, ICP filtering, routing into a CRM or outreach tool — live in our
[apollo-apify-lead-signal-pipeline](https://github.com/avalux-io/apollo-apify-lead-signal-pipeline)
and [lead-intake-router](https://github.com/avalux-io/lead-intake-router).
Score first, spend enrichment credits only on the prospects that earn it.

## Tools we use

We build on [Firecrawl](https://firecrawl.link/eli-agbodovie) for web scraping
and search in our automation work. That link is an affiliate link — if you sign
up through it, Avalux earns a commission at no extra cost to you, and new users
get 10% off their first purchase.
