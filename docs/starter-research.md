# Calgary Open Data Scraper starter: research and verification notes

Checked on 2026-12-17 against the live Apify API, the live Actor build, the Actor source, the public data.calgary.ca views and catalogue endpoints and a live beta Actor run.

## Product facts

- Actor: `benthepythondev/calgary-open-data-scraper` (id `d1OnvHLm1Dp47ARt0`), page https://apify.com/benthepythondev/calgary-open-data-scraper
- Live title: "Calgary Open Data Scraper"
- Actor stats on 2026-12-17: 123 total runs, 2 total users, 1 user in the last 7, 30 and 90 days, 29 of 29 public runs succeeded in the last 30 days, no ratings or written reviews, 0 bookmarks
- Created 2026-07-28T11:54:02.166Z, last modified 2026-11-17T20:23:34.290Z; prior build `1.0.1` (`kvekcWeBZ24PAQa9a`, SUCCEEDED 2026-07-28T11:54:14.229Z)
- Default run options on the Actor: build `latest`, timeout 300 seconds, memory 512 MB (the starter pins `memory=512` so the start event is charged once)
- Input schema: `query` (string, default `""`) and `maxResults` (integer 1 to 1000, default and prefill 3)
- Output: one row per catalogue record with `id`, `owner_id`, `tableauthor_id`, `name`, `description`, `type`, `tableauthor_type`, `grants_type`, `category`, `oid`, `tags`, `flags`, `locked`, `rights`, `source` and `scraped_at`
- Live sample run used for example rows: beta build `1.0.2` (`9crRpeTchNWqolfrL`), run `yGXtSZfgokKJ5BcLY`, dataset `0SqosFuyQ7SSismLh`, started 2026-12-17T07:25:26.824Z, finished 2026-12-17T07:25:30.262Z, SUCCEEDED, 3 rows for `{"maxResults":3}`, usage about $0.00016

### Live pricing (pay per event, per plan)

| Event | Free | Bronze | Silver | Gold | Platinum | Diamond |
| --- | --- | --- | --- | --- | --- | --- |
| `apify-actor-start` | $0.00005 | $0.000045 | $0.0000425 | $0.00004 | $0.0000375 | $0.000035 |
| `apify-default-dataset-item` | $0.0025 | $0.00225 | $0.002125 | $0.002 | $0.001875 | $0.00175 |

The Free plan price is $2.50 per 1,000 results. The Gold plan price is $2.00 per 1,000 results and the Store page lists "from $2.00 / 1,000 results". The Diamond plan price is $1.75 per 1,000 results. The start event is charged once per GB of memory, minimum one event.

## Source behavior verified from calgary-open-data-scraper/apify-actor/src/main.py

- Validates `maxResults` as an integer clamped to 1 to 1000 (default 3) and renders `https://data.calgary.ca/api/views.json?limit={maxResults}` with a GET request and no other query parameters.
- Sends the Actor user agent `benthepythondev Apify Actor/1.0 (+https://apify.com/benthepythondev)`, follows redirects and uses a 90 second request timeout.
- Retries transient timeouts, 408, 425, 429, 500, 502, 503 and 504 responses up to 4 attempts with linear backoff (2, 4 and 6 seconds). On no usable response it raises a RuntimeError and the run fails.
- Parses the JSON array as the row list, maps `id`, `owner.id`, `tableAuthor.id`, `name`, `description`, `owner.type`, `tableAuthor.type`, `grants.0.type`, `category`, `oid`, `tags`, `flags`, `locked` and `rights` into the lowercase output fields, adds `source` (`Calgary Open Data`) and `scraped_at` (UTC ISO timestamp), and slices the rows to `maxResults`.
- Applies `query` client-side against `name`, `title`, `notes`, `description` and `id` when non-empty. When no row matches it raises a RuntimeError and the run fails instead of reporting an empty success.
- Uses no proxy, no upstream key and no dataset detail lookups. It does not fetch dataset rows, files or metadata beyond the view record.

## Live upstream probes (2026-12-17)

- `https://data.calgary.ca/api/views.json?limit=3` answered HTTP 200 with a JSON array of 3 view objects. `limit=25` returned 25 rows, first id `3rjx-4hx9`, last id `3bzh-9758`.
- The first row on 2026-12-17 was `3rjx-4hx9`, "Solar Projects Service", owner `ikwz-m2v4` (Open Data Administrator SE), type `interactive`, `category: null`, `oid: 42774617`, `flags: ["default","ownerMayBeContacted","restorable","restorePossibleForType"]`, `locked: false`, `rights: ["read"]`, `grants: [{"type":"viewer","flags":["public"]}]`. Its `metadata.custom_fields["License/Attribution"]["License URL"]` is `https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa`.
- `https://data.calgary.ca/api/views/{id}.json` answered HTTP 200 with the full view object for `3rjx-4hx9`.
- `https://data.calgary.ca/d/{id}` answered HTTP 200 for the sample ids; the portal dataset page is a Socrata-rendered HTML page.
- `https://data.calgary.ca/resource/{id}.json?$limit=1` answered HTTP 200 with `application/json` for `3rjx-4hx9`, returning one row with fields such as `bu`, `address`, `unit` and `the_geom`.
- `https://data.calgary.ca/api/catalog/v1?limit=1` answered HTTP 200 with `resultSetSize: 10000`.
- `https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa` answered HTTP 200 with the Open Calgary Terms of Use story. Its description states: "The Information Provider grants you a worldwide, royalty-free, perpetual, non-exclusive license to use the Information, including for commercial purposes, subject to the terms below." and "Acknowledge the source of the Information by including any attribution statement specified by the Information Provider(s) and, where possible, provide a link to this license."
- `https://data.calgary.ca/` answered HTTP 200. The meta description and canonical title identify the portal as Open Calgary.

## Adjacent and competing Store listings (Apify Store API, 2026-12-17)

The Store API search for `open data`, `socrata`, `calgary`, `city open data`, `municipal open data`, `data.calgary.ca`, `calgary open data` and `open data catalogue` returned Socrata and city-permit listings but no duplicate Calgary catalogue scraper. The category is small and discovery is the main gap.

| Actor | Price on Free plan | Monthly users (total) | Rating | Notes |
| --- | --- | --- | --- | --- |
| https://apify.com/themineworks/socrata-open-data | $0.005 start plus $0.001 per record ($1.00 per 1,000) | 1 (12) | No ratings | Socrata portal dataset search and rows with SoQL filters; 111 total runs |
| https://apify.com/datamule/socrata-soda-extractor | $0.0005 per dataset item ($0.50 per 1,000) | 1 (2) | No ratings | Socrata Open Data Scraper for NYC 311, Chicago Crime and similar datasets to CSV; 197 total runs |
| https://apify.com/parseforge/canada-open-data-scraper | $0.02 per result ($20.00 per 1,000) | 1 (2) | No ratings | Canada Open Data Catalog Scraper; 193 total runs |
| https://apify.com/yadroo/data-gov-datasets | $0.001 start plus $0.002 per catalog row ($2.00 per 1,000) | 1 (2) | No ratings | Data.gov Dataset Search API for the US government open data catalog; 474 total runs |
| https://apify.com/pink_comic/calgary-building-permit-leads | $0.0001 start plus $0.002 per permit row | 1 (2) | No ratings | Calgary building permit leads from data.calgary.ca; 33 total runs |
| https://apify.com/benthepythondev/calgary-open-data-scraper | $0.00005 start plus $0.0025 per result ($2.50 per 1,000 on Free) | 1 (2) | No ratings | Calgary Open Data catalogue metadata from data.calgary.ca; 123 total runs before verification |

The Store API does not return written review text. No listing in this set had written reviews on 2026-12-17.

## Voice of the customer and market context

- Apify buyer preferences recorded in the engine playbook: buyers value clean data, per-run spending caps and easy API or workflow use, and dislike costs that climb at scale and runs without a cost estimate (https://www.trustpilot.com/review/apify.com?page=3).
- Verified live on 2026-12-17 on the Spain, Italy, Portugal and France Idealista Actor review page (https://apify.com/igolaizola/idealista-scraper/reviews, 4.60 from 23 reviews at probe time):
  - "Very happy with this actor. I've been using it succesfully for a few months with no issues, highly recommend!" (scottjrankin, 15 days ago).
  - "The documentation is clear, and the input parameters are intuitive. I was able to get my first run going in under 5 minutes and export everything to an Excel sheet without a hitch." (nominated_country, 10 months ago).
  - "scraping is innacurate" (FOCA_SEAL, 8 months ago).
- Exact category revenue and conversion rates are not public, so this research makes no revenue claim.

## Data rights and attribution

- `https://data.calgary.ca/api/views.json` is a public keyless catalogue endpoint. The Actor reads only view metadata and does not access private data, bypass authentication or download dataset files.
- The Open Calgary Terms of Use grant a worldwide, royalty-free, perpetual, non-exclusive license including commercial purposes, with source acknowledgment and, where possible, a link to the license. View records also carry a `License/Attribution` metadata field pointing to that story, and some views carry additional supplier or update-frequency metadata.
- Every row preserves `source` and `scraped_at`. The starter links only to Apify pages, Apify API documentation and the official data.calgary.ca portal. It copies no competitor code, branding, listing text or review content into the package.

## Why a starter for this actor

- No public starter repository existed for this actor: `gh api repos/benthepythondev00/starter-calgary-open-data-scraper` returned 404 on 2026-12-17, and no `calgary-open-data-scraper` starter directory existed under `_marketing/ecosystem/`.
- The Actor had 1 monthly user and 2 total users while 29 of 29 public runs succeeded in the last 30 days. Adjacent open-data listings also have 1 to 12 monthly users, so the gap is discovery and a clear first run rather than reliability.
- The default input returns only 3 rows. The starter adds `--query`, `--max-results` up to 1000, JSON and CSV output, `dataset_url` and `api_url` joins, derived description/category/locked/readable flags, and a computed `maxTotalChargeUsd` cap.

## What the starter adds beyond the raw Actor

| Field | Rule |
| --- | --- |
| `dataset_url` | `https://data.calgary.ca/d/{id}` when `id` is non-empty; `null` otherwise |
| `api_url` | `https://data.calgary.ca/resource/{id}.json` when `id` is non-empty; `null` otherwise |
| `has_description` | `true` when `description` contains non-whitespace text, else `false` |
| `is_categorized` | `true` when `category` contains non-whitespace text, else `false` |
| `is_locked` | Boolean form of `locked`; `null` when missing, blank or unrecognized |
| `is_readable` | `true` when `rights` includes `read`; `false` for other non-empty rights; `null` when missing or empty |
| `records_returned` | Number of rows returned in the run |
| `described_returned` | Rows with `has_description` equal to `true` |
| `categorized_returned` | Rows with `is_categorized` equal to `true` |
| `locked_returned` | Rows with `is_locked` equal to `true` |
| `readable_returned` | Rows with `is_readable` equal to `true` |

The CLIs clamp `maxResults` to 1 to 1000, trim `query`, omit a blank query from the input, compute the Free-plan worst-case `maxTotalChargeUsd` from `maxResults` and memory, set `memory=512` so the start event is one event, support JSON and CSV output and print the exact request with `--dry-run` without reading `APIFY_TOKEN`.

## Verified commands

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 python/calgary_open_data_cli.py --max-results 3 --dry-run
node node/calgary_open_data_cli.mjs --query solar --max-results 20 --dry-run
```

## Sources

- https://apify.com/benthepythondev/calgary-open-data-scraper
- https://api.apify.com/v2/acts/d1OnvHLm1Dp47ARt0
- https://apify.com/benthepythondev/calgary-open-data-scraper.md
- https://apify.com/benthepythondev/calgary-open-data-scraper/api/openapi
- https://data.calgary.ca/
- https://data.calgary.ca/api/views.json
- https://data.calgary.ca/api/catalog/v1
- https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa
- https://data.calgary.ca/d/3rjx-4hx9
- https://data.calgary.ca/resource/3rjx-4hx9.json
- https://apify.com/themineworks/socrata-open-data
- https://apify.com/datamule/socrata-soda-extractor
- https://apify.com/parseforge/canada-open-data-scraper
- https://apify.com/yadroo/data-gov-datasets
- https://apify.com/pink_comic/calgary-building-permit-leads
- https://www.trustpilot.com/review/apify.com?page=3
- https://docs.apify.com/platform/actors/monetize/pay-per-event
