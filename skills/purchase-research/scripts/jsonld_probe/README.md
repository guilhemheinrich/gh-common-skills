# jsonld_probe

A small, polite, standard-library-only Python tool (3.10+) for the
`purchase-research` skill. It reads the schema.org JSON-LD that many pages embed
(`<script type="application/ld+json">`) and normalizes three things:

- ratings: `AggregateRating` (ratingValue, reviewCount or ratingCount, bestRating, worstRating),
- offers: `Product` / `Offer` / `AggregateOffer` (name, brand, sku, gtin, price, currency,
  availability, url, seller, priceValidUntil),
- organizations: name, url, sameAs.

The agent can then verify an offer's price or read an aggregate rating without
parsing a whole page. Every result carries the exact URL and a UTC timestamp, so
it can be cited with its source and date.

## What it will do

- Fetch one URL at a time with an honest User-Agent, after reading and obeying
  the host's `robots.txt`.
- Parse HTML you saved from your own browser (`--html`), with no network at all.
- Say clearly why it has nothing: `blocked_by_robots`, `bot_check`, `http_error`, ...

## What it will not do

- No browser User-Agent spoofing. The default is
  `purchase-research-jsonld-probe/0.1 (personal research tool)`. `--user-agent`
  exists to identify yourself differently, never to look like a browser. Spoofing
  a browser user agent is against the skill's rules.
- No proxies (environment proxies are ignored), no cookie jar, no JavaScript.
- No solving or bypassing of bot checks, CAPTCHAs or interstitials.
- No robots.txt override. A disallowed path is not requested at all.
- No retries on 401, 403, 429 or 5xx. After a 429 the rest of the run skips that host.
- No unreported cross-host redirects: a redirect to another registrable host is not
  followed; it is reported (`final_url`, `cross_host_redirect: true`).
- No scraping of Trustpilot while its robots.txt disallows it (see below).

Politeness limits: at least 2 s between requests to one host (`--delay`, minimum
enforced 1 s), 20 URLs per run (`--max-urls`), 20 s page timeout, 10 s robots.txt
timeout, response body capped at 3 MB, `Accept-Language` from `--lang` (default `fr`).
Cookies and credentials are never sent or logged.

## Facts found on 2026-12-07 about Trustpilot

- `https://www.trustpilot.com/robots.txt` contains `User-agent: *` followed by
  `Disallow: /`. Only named search bots are allowed.
- A plain request with an honest user agent to `https://www.trustpilot.com/review/<domain>`
  returned HTTP 403 with a "Verifying Connection" bot-check page.

So this tool reports `blocked_by_robots` for any Trustpilot review URL and makes
no request to the page itself (only to robots.txt). It is not worked around. The
way to use Trustpilot data is the offline workflow below.

## Usage

```
python probe.py [options] URL [URL ...]
python probe.py --html FILE [--source-url URL]      # FILE may be - for stdin
```

Options: `--user-agent`, `--lang`, `--delay`, `--max-urls`, `--timeout`, `--source-url`.
Output is JSON Lines on stdout (one object per input); human-readable messages go to
stderr.

```
python probe.py https://shop.example.test/product-page
python probe.py --delay 3 https://shop-a.example.test/p1 https://shop-b.example.test/p2
```

### Docker

```
docker build -t jsonld-probe .
docker run --rm jsonld-probe https://shop.example.test/product-page
```

Offline, with a saved file mounted read-only (the container has no need to reach
the page; the network is only used for URL mode):

```
docker run --rm -v "$PWD/page.html:/data/page.html:ro" jsonld-probe \
  --html /data/page.html --source-url https://shop.example.test/product-page
docker run --rm -i jsonld-probe --html - < page.html
```

In Git Bash on Windows, set `MSYS_NO_PATHCONV=1` before `docker run` so the
`/data/...` path is not rewritten. Building needs no network beyond pulling the
`python:3.12-slim` base image.

## Offline workflow for a Trustpilot page

1. Open the review page (for example `https://www.trustpilot.com/review/<domain>`) in
   your own browser, as a normal visit.
2. Save it with the browser's Save As (HTML only is enough), or copy the page source
   into a file.
3. Run `python probe.py --html saved.html --source-url https://www.trustpilot.com/review/<domain>`.

`ratingValue` and `reviewCount` come from the page's JSON-LD. The star histogram, the
claimed-profile status and the invitation data are NOT in the JSON-LD: read them from
the page itself (see `references/trust-assessment.md`).

## Output

One JSON object per input:

| Field | Meaning |
|---|---|
| `input` | the URL, or the file path for `--html` |
| `final_url` | URL after redirects; with `--html`, the `--source-url` or null |
| `fetched_at` | UTC ISO time; with `--html`, the file's modification time (stdin: now), plus the note `offline` |
| `http_status` | integer, or null (offline, robots block, network error) |
| `status` | `ok`, `no_jsonld`, `blocked_by_robots`, `bot_check`, `http_error`, `network_error`, `parse_error`, `skipped_max_urls`, `skipped_host_stopped` (after a 429 on that host) |
| `hint` | what to do next, or null |
| `cross_host_redirect` | true when the final URL is on another registrable host |
| `ratings` | list of `{item_type, item_name, rating_value, review_count, best, worst, source_node_type}` |
| `offers` | list of `{product_name, brand, sku, gtin, price, price_number, currency, availability, url, seller, price_valid_until, offer_type, high_price, offer_count}` |
| `organizations` | list of `{name, url, same_as}` |
| `raw_types` | sorted list of every `@type` seen |
| `notes` | list of strings (robots rule, parse problems, `offline`, truncation) |

Details: `price` is the string as found, `price_number` a float (handles `1 299,00`
and `1,299.00`); `availability` is the short form such as `InStock`; for an
`AggregateOffer`, `price_number` is `lowPrice`, `offer_type` stays `AggregateOffer`, and
`high_price` and `offer_count` are filled. `@graph`, top-level lists and nested nodes
are flattened. Invalid JSON in one block is recorded in `notes` and the other blocks
are still read; trailing commas are repaired when that is the only problem.

A bot-check is detected when the status is 403, 429 or 503, when the page title contains
Verifying, Just a moment, Attention Required, Access Denied or captcha, or when the body is
under 2000 bytes and contains such words. The hint is then
`open the page in a normal browser, then save it and use --html`.

## Exit codes

- 0: every input ended as `ok`, `no_jsonld`, `blocked_by_robots` or a skip.
- 1: at least one input ended as `http_error`, `network_error`, `bot_check` or `parse_error`.
- 2: usage error (bad arguments, unreadable `--html` file).

## Tests

```
python -m unittest discover -s tests
```

The tests use synthetic fixtures and stubs; they never touch the network.

## Legal note

Respect each site's terms of use. This is a personal research tool for low-volume use:
a handful of pages per session, never a crawler.
