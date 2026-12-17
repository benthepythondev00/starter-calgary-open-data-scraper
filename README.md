# Calgary Open Data Scraper Starter: Python and Node.js CLI for Calgary Open Data catalogue records

Query the [Calgary Open Data Scraper Apify Actor](https://apify.com/benthepythondev/calgary-open-data-scraper) from your terminal and get structured Calgary Open Data catalogue records as JSON or CSV. Each row carries `id`, `owner_id`, `tableauthor_id`, `name`, `description`, `type`, `tableauthor_type`, `grants_type`, `category`, `oid`, `tags`, `flags`, `locked`, `rights`, `source` and `scraped_at`. The starter adds `dataset_url`, `api_url`, `has_description`, `is_categorized`, `is_locked`, `is_readable` and run totals. Python 3.9+ and Node.js 18+ clients share the same flags and have no third-party dependencies. You need only a free Apify API token; the Calgary open data endpoint is public and keyless.

The default input is `{"maxResults": 3}` and returns the first three records from `https://data.calgary.ca/api/views.json?limit=3` at run time. On December 17, 2026 beta build `1.0.2` run `yGXtSZfgokKJ5BcLY` returned three records: `Solar Projects Service` (`3rjx-4hx9`, no category), `Sustainable Infrastructure - Green Buildings` (`dtv7-4cca`, category `Environment`) and `Parks inside the City of Calgary` (`g9tt-m7s3`, category `Recreation and Culture`). The portal catalogue endpoint `https://data.calgary.ca/api/catalog/v1?limit=1` reported `resultSetSize: 10000` on December 17, 2026. The Actor accepts `maxResults` from 1 to 1000 and passes it as the `limit` parameter on the views endpoint.

Last verified: December 17, 2026 against live Actor `d1OnvHLm1Dp47ARt0`, beta build `1.0.2` (`9crRpeTchNWqolfrL`), run `yGXtSZfgokKJ5BcLY` (3 rows, dataset `0SqosFuyQ7SSismLh`).

## Quick start

1. Create a free Apify account and copy an API token from [Apify Console - API and Integrations](https://console.apify.com/settings/integrations). The Free plan includes $5 of monthly platform usage.
2. Export the token in your shell:

```bash
export APIFY_TOKEN="apify_api_..."
```

3. Fetch the first 3 Calgary Open Data records with Python or Node.js:

```bash
python3 python/calgary_open_data_cli.py
node node/calgary_open_data_cli.mjs
```

4. Filter the fetched slice, fetch 20 records and write JSON plus CSV:

```bash
python3 python/calgary_open_data_cli.py --query solar --max-results 20 --output datasets.json --csv datasets.csv
```

5. Preview the request and worst-case charge without calling Apify or reading a token:

```bash
node node/calgary_open_data_cli.mjs --query solar --max-results 20 --dry-run
```

Both commands print a JSON array of catalogue rows. Add `--output datasets.json` to save the full rows or `--csv datasets.csv` to write a flat 27-column table for a spreadsheet, database or join.

### curl equivalent

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/benthepythondev~calgary-open-data-scraper/run-sync-get-dataset-items?maxTotalChargeUsd=0.00755&memory=512" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"maxResults":3}'
```

For `maxResults=20` use `maxTotalChargeUsd=0.05005`; for 100 rows use `0.25005`; for 1000 rows use `2.50005`.

## What is included

| File | Purpose |
| --- | --- |
| `python/calgary_open_data_cli.py` | Zero-dependency Python 3.9+ CLI for `run-sync-get-dataset-items`, with `--query`, `--max-results`, dry-run preview, computed charge cap, JSON and CSV output |
| `node/calgary_open_data_cli.mjs` | Zero-dependency Node.js 18+ ESM CLI with the same flags, validation, charge cap and dry-run output |
| `examples/sample-input.json` | Ready input for the default 3 catalogue records |
| `examples/sample-output.json` | Three real rows from live beta Actor run `yGXtSZfgokKJ5BcLY` on December 17, 2026 (dataset `0SqosFuyQ7SSismLh`), plus starter derived fields |
| `tests/test_starter.py` | Offline unit tests for input clamping, query trimming, cost caps, URL helpers, derived fields, run totals, CSV output, sample contracts, schema copies and both CLIs in dry-run mode |
| `docs/starter-research.md` | Live pricing, competing listings, customer voice, upstream behavior, data rights and verification notes |
| `schema/input-schema.json` | Input schema copied from the Actor package |
| `schema/dataset-schema.json` | Dataset view schema copied from the Actor package |
| `schema/output-schema.json` | Output schema copied from the Actor package |
| `schema/actor-snapshot.json` | Live Actor identity, per-plan pricing, build and sample run snapshot |
| `skills/calgary-open-data-scraper-starter/SKILL.md` | Agent Skill for coding assistants |
| `llms.txt` | Short machine-readable map for coding agents |

## CLI options

| Option | Python | Node.js | Description |
| --- | --- | --- | --- |
| Query | `--query solar` | `--query solar` | Optional case-insensitive filter checked against `name`, `title`, `notes`, `description` and `id` on the fetched records. Default: empty (no filter). |
| Max results | `--max-results 3` | `--max-results 3` | Maximum records requested from the portal and saved to the dataset, 1 to 1000 (default 3). |
| Spending cap | `--max-charge 0.01` | `--max-charge 0.01` | Sent as Apify `maxTotalChargeUsd`. Default: computed worst case from row count and memory. |
| Timeout | `--timeout 300` | `--timeout 300` | Apify run timeout in seconds. |
| Memory | `--memory 512` | `--memory 512` | Apify run memory in MB, 512 to 1024 (default 512, keeps `apify-actor-start` at one event). |
| Token | `--token ...` | `--token ...` | Apify token. Default: `APIFY_TOKEN` environment variable. |
| JSON file | `--output datasets.json` | `--output datasets.json` | Write full rows to a file. |
| CSV file | `--csv datasets.csv` | `--csv datasets.csv` | Write the flat catalogue table. |
| Dry run | `--dry-run` | `--dry-run` | Print the exact request, input and charge cap without calling Apify. |

Examples:

```bash
# Preview the request and spending cap before running
python3 python/calgary_open_data_cli.py --dry-run

# Filter the first 20 records and write JSON plus CSV
node node/calgary_open_data_cli.mjs --query solar --max-results 20 --output datasets.json --csv datasets.csv

# Set a lower spending ceiling than the computed worst case
python3 python/calgary_open_data_cli.py --max-results 50 --max-charge 0.06
```

Both CLIs clamp `--max-results` to 1 to 1000 before calling the Actor, which is the schema maximum and the largest `limit` the views endpoint accepts. A blank `--query` is omitted from the input object.

## Output and derived fields

Every row keeps the Actor fields observed on live runs:

| Field | Meaning |
| --- | --- |
| `id` | Socrata view identifier for the dataset, for example `3rjx-4hx9`. |
| `owner_id` | Owner identifier from the view record. |
| `tableauthor_id` | Table author identifier from the view record. |
| `name` | Dataset title shown on the Calgary Open Data portal. |
| `description` | Dataset description from the portal. |
| `type` | Owner type from the view record, for example `interactive`. |
| `tableauthor_type` | Table author type from the view record. |
| `grants_type` | First grant type on the view record, for example `viewer`. |
| `category` | Portal category when assigned; `null` when the view has no category. |
| `oid` | Socrata object identifier for the view. |
| `tags` | Portal tags when present; `null` otherwise. |
| `flags` | Portal view flags list, for example `default`, `ownerMayBeContacted`, `restorable`, `restorePossibleForType`. |
| `locked` | Whether the view is locked in the portal. |
| `rights` | Portal rights list, for example `["read"]`. |
| `source` | Constant `Calgary Open Data`. |
| `scraped_at` | UTC ISO timestamp when the Actor built the row. |

The starter adds fields that make an export easier to link, filter and load into a spreadsheet or database:

| Derived field | Rule |
| --- | --- |
| `dataset_url` | `https://data.calgary.ca/d/{id}` when `id` is non-empty; `null` otherwise. |
| `api_url` | `https://data.calgary.ca/resource/{id}.json` when `id` is non-empty; `null` otherwise. |
| `has_description` | `true` when `description` contains non-whitespace text, else `false`. |
| `is_categorized` | `true` when `category` contains non-whitespace text, else `false`. |
| `is_locked` | Boolean form of `locked`; `null` when missing, blank or unrecognized. |
| `is_readable` | `true` when `rights` includes `read`, `false` for other non-empty rights; `null` when `rights` is missing or empty. |
| `records_returned` | Number of rows in the run. |
| `described_returned` | Rows with `has_description` equal to `true`. |
| `categorized_returned` | Rows with `is_categorized` equal to `true`. |
| `locked_returned` | Rows with `is_locked` equal to `true`. |
| `readable_returned` | Rows with `is_readable` equal to `true`. |

The sample run returned `dataset_url` values `https://data.calgary.ca/d/3rjx-4hx9`, `https://data.calgary.ca/d/dtv7-4cca` and `https://data.calgary.ca/d/g9tt-m7s3`; the matching `api_url` values returned HTTP 200 when probed on December 17, 2026.

## How the Actor works

1. It reads `maxResults` from the input, defaults to 3 and clamps the value to 1 to 1000.
2. It sends `GET https://data.calgary.ca/api/views.json?limit={maxResults}` with the Actor user agent, a 90 second timeout, redirects enabled and up to 4 attempts with linear backoff on transient timeouts and 408, 425, 429, 500, 502, 503 and 504 responses.
3. When `query` is non-empty it filters the returned rows case-insensitively across `name`, `title`, `notes`, `description` and `id` before saving them.
4. It maps the portal fields listed above, adds `source` and `scraped_at`, and writes one row per record to the default dataset.
5. If the upstream request fails or no record matches, the run fails with a clear error instead of reporting an empty success.

The Actor uses limited permissions and requests only dataset write access. It does not call any private portal endpoint, does not download dataset rows or files, and does not use a proxy or upstream key.

## Understand the source and its limits

- **Catalogue metadata only:** the Actor reads the portal's view catalogue response. It returns dataset names, descriptions, identifiers, categories, flags and rights, not the rows inside each dataset. Use `api_url` to query a dataset's rows through the Socrata resource endpoint when that dataset exposes one.
- **Slice, then filter:** `maxResults` is sent to the portal as the `limit` parameter, and `query` is applied client-side to the records in that response. A narrow query can return zero rows when none of the first `maxResults` records match; raise `maxResults` to widen the slice or clear `query`.
- **Order follows the portal:** the views endpoint returns records in the portal's own order for the requested limit. The starter does not reorder, paginate or deduplicate records beyond the Actor's mapping.
- **Catalogue size:** the catalogue endpoint reported `resultSetSize: 10000` on December 17, 2026, while a single run requests at most 1000 records. This starter documents that cap and does not paginate the full catalogue.
- **Live records change:** dataset names, categories, descriptions, flags and rights change as City staff publish or update datasets. Keep `id`, `source` and `scraped_at` with exports so changed rows can be reconciled.
- **Upstream availability:** the City of Calgary open data portal can be unavailable or respond slowly. The Actor retries transient failures, but it cannot guarantee uptime or field stability.

## Pricing and cost control

The Actor uses pay-per-event pricing. On the Free plan it charges `$0.00005` when a run starts and `$0.0025` for each record saved to the default dataset, which is `$2.50` per 1,000 records. Gold plans pay `$0.00004` per start event and `$0.002` per result (`$2.00` per 1,000 records, the price shown on the Store page as "from $2.00 / 1,000 results"). Bronze, Silver, Platinum and Diamond rates are listed in `llms.txt` and `schema/actor-snapshot.json`.

Both CLIs compute the worst-case Free-plan charge as `ceil(memory / 1024) * $0.00005 + maxResults * $0.0025` and send it as `maxTotalChargeUsd`. With the default `maxResults=3` and `memory=512` the cap is `$0.00755`; 20 records cap at `$0.05005`; 1000 records cap at `$2.50005`. Apify charges only for rows actually saved, so a run that returns fewer rows costs less than the cap. Use `--dry-run` to inspect the request and cap before spending.

## Data rights and attribution

The sample view records carry a `License/Attribution` metadata field pointing to the [Open Calgary Terms of Use](https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa) on `data.calgary.ca`. That page states the Information Provider grants a worldwide, royalty-free, perpetual, non-exclusive license to use the Information, including for commercial purposes, and requires acknowledgment of the source with the attribution statement specified by the Information Provider and, where possible, a link to the license.

Check the current terms and the metadata of each dataset before redistributing records or files. Different views can carry different suppliers, update frequencies and attribution notes. Preserve `id`, `source` and `scraped_at`, credit The City of Calgary for the source metadata, and verify consequential decisions against the authoritative portal.

## FAQ

### What does Calgary Open Data Scraper return?

One row per Calgary Open Data catalogue record with `id`, owner and table author identifiers, name, description, owner and table author types, first grant type, category, object id, tags, flags, locked state, rights, source and scrape timestamp. The starter adds dataset and API URLs, description/category/locked/readable flags and run totals.

### Who is it for?

Civic and policy analysts, journalists, researchers, data engineers, spreadsheet users and coding agents who need a repeatable list of Calgary datasets with stable identifiers and links back to the portal. It is a discovery layer, not a replacement for downloading the rows of a specific dataset.

### How much does a run cost?

On the Free plan, `$0.00005` per start event plus `$0.0025` per saved result, so 3 rows cap at `$0.00755` and 1000 rows cap at `$2.50005`. Higher Apify plans pay less per result. Always check the `--dry-run` output and set `--max-charge` if you need a hard ceiling.

### Do I need a City of Calgary account or API key?

No. The portal endpoint is public and the Actor sends no upstream credentials. You need a free Apify API token to call the Actor.

### How do I export CSV or Excel?

Pass `--csv datasets.csv` to either CLI for a flat 27-column CSV file, or open the default dataset on the Actor run page and choose CSV or Excel from the download menu.

### Why did my query return no rows?

The `query` filter runs on the records fetched with `maxResults`, not across the whole catalogue. Raise `maxResults` to fetch a wider slice, clear the query, or check the Actor log for an upstream error.

### Can I schedule it?

Yes. Save a Task with the input you want and attach an Apify Schedule. Keep the schedule input in the Task so the queried slice and spending cap are reviewable.

### Is this an official City of Calgary or Apify product?

No. The Actor and this starter are independent tools that read a public portal endpoint and link back to the authoritative source. City and portal names describe compatibility only.

## Attribution

Built for the [Calgary Open Data Scraper Apify Actor](https://apify.com/benthepythondev/calgary-open-data-scraper). Source data: [Calgary Open Data](https://data.calgary.ca/) under the [Open Calgary Terms of Use](https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa). This repository is an independent MIT-licensed starter, not an official City of Calgary, Socrata or Apify product. Preserve `source`, `id` and `scraped_at` when republishing rows.
