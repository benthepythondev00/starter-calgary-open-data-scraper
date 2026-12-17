---
name: calgary-open-data-scraper-starter
description: Look up City of Calgary Open Data catalogue records with the Calgary Open Data Scraper Apify Actor. Returns JSON rows with id, owner_id, tableauthor_id, name, description, type, tableauthor_type, grants_type, category, oid, tags, flags, locked, rights, source, scraped_at plus derived dataset_url, api_url, has_description, is_categorized, is_locked, is_readable and run counts. Use for Calgary open data dataset discovery, civic analysis, CSV exports, dashboards and agent workflows in Python or Node.js. No data.calgary.ca account or API key needed.
---

# Calgary Open Data Scraper Starter

## What this skill does

This skill runs the public [Calgary Open Data Scraper Apify Actor](https://apify.com/benthepythondev/calgary-open-data-scraper) and returns catalogue records from [Calgary Open Data](https://data.calgary.ca/) as structured JSON rows. Each row carries `id`, `owner_id`, `tableauthor_id`, `name`, `description`, `type`, `tableauthor_type`, `grants_type`, `category`, `oid`, `tags`, `flags`, `locked`, `rights`, `source` and `scraped_at` plus starter fields `dataset_url`, `api_url`, `has_description`, `is_categorized`, `is_locked`, `is_readable`, `records_returned`, `described_returned`, `categorized_returned`, `locked_returned` and `readable_returned`. The Actor reads the public keyless `https://data.calgary.ca/api/views.json` endpoint, so only a free Apify token is needed.

Use it when a task asks for Calgary Open Data dataset names, identifiers, categories, links or catalogue metadata for a dashboard, spreadsheet, database or agent workflow. It returns catalogue metadata only, up to the requested `maxResults` (1 to 1000). It does not return the rows inside a dataset, does not paginate the whole catalogue (resultSetSize 10000 on December 17, 2026), and its optional `query` filter only matches `name`, `title`, `notes`, `description` or `id` inside the fetched slice.

## Setup

1. Get an Apify API token from [Apify Console](https://console.apify.com/settings/integrations) and export it as `APIFY_TOKEN`.
2. Run the bundled starter from this repository:

```bash
python3 python/calgary_open_data_cli.py --max-results 20 --output datasets.json --csv datasets.csv
```

3. Or call the Actor directly:

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/benthepythondev~calgary-open-data-scraper/run-sync-get-dataset-items?maxTotalChargeUsd=0.05005&memory=512" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"maxResults":20}'
```

4. Or use the Node.js client with the same flags:

```bash
node node/calgary_open_data_cli.mjs --max-results 20 --output datasets.json --csv datasets.csv
```

## Inputs

| Field | Type | Notes |
| --- | --- | --- |
| `query` | string | Optional case-insensitive filter on `name`, `title`, `notes`, `description` or `id` within the fetched slice. Default empty. |
| `maxResults` | integer | 1 to 1000 records. Actor default and prefill is 3. Sent as the portal `limit` parameter. |

The CLI also accepts `--max-charge`, `--timeout`, `--memory`, `--token`, `--output`, `--csv` and `--dry-run`.

## Output fields

| Field | Meaning |
| --- | --- |
| `id` | Socrata view identifier, for example `3rjx-4hx9`. |
| `owner_id` | Owner identifier from the view record. |
| `tableauthor_id` | Table author identifier from the view record. |
| `name` | Dataset title shown on the portal. |
| `description` | Dataset description from the portal. |
| `type` | Owner type, for example `interactive`. |
| `tableauthor_type` | Table author type. |
| `grants_type` | First grant type, for example `viewer`. |
| `category` | Portal category when assigned; `null` otherwise. |
| `oid` | Socrata object identifier for the view. |
| `tags` | Portal tags when present; `null` otherwise. |
| `flags` | Portal view flags list. |
| `locked` | Whether the view is locked in the portal. |
| `rights` | Portal rights list, for example `["read"]`. |
| `source` | Constant `Calgary Open Data`. |
| `scraped_at` | UTC ISO timestamp when the Actor built the row. |
| `dataset_url` | Link to `https://data.calgary.ca/d/{id}`, or `null` when id is empty. |
| `api_url` | Link to `https://data.calgary.ca/resource/{id}.json`, or `null` when id is empty. |
| `has_description` | `true` when description contains non-whitespace text. |
| `is_categorized` | `true` when category contains non-whitespace text. |
| `is_locked` | Boolean form of `locked`, or `null` when missing or unrecognized. |
| `is_readable` | `true` when `rights` includes `read`; `false` for other non-empty rights; `null` when missing. |
| `records_returned` | Number of rows in the run. |
| `described_returned` | Rows with `has_description` equal to `true`. |
| `categorized_returned` | Rows with `is_categorized` equal to `true`. |
| `locked_returned` | Rows with `is_locked` equal to `true`. |
| `readable_returned` | Rows with `is_readable` equal to `true`. |

## Cost rule

On the Free Apify plan the Actor charges $0.0025 per result ($2.50 per 1,000 results) plus a $0.00005 Actor Start event. Gold plans pay $0.002 per result ($2.00 per 1,000 from the Store page) and $0.00004 per start event. The starter computes `maxTotalChargeUsd` from `maxResults` and memory, sets `memory=512` so the start event is charged once, and prints the request with `--dry-run` before spending. Default `maxResults=3` caps at `$0.00755`; `maxResults=20` caps at `$0.05005`; `maxResults=1000` caps at `$2.50005`. Apify charges only for rows actually saved.

## Limits

The Actor returns catalogue metadata from `https://data.calgary.ca/api/views.json`, not the rows of any dataset. The portal catalogue endpoint reported `resultSetSize: 10000` on December 17, 2026, and a single run requests at most 1000 records. The `query` filter is client-side on the fetched slice. For dataset rows, call the `api_url` on a dataset that exposes a Socrata resource endpoint. Check the [Open Calgary Terms of Use](https://data.calgary.ca/d/Open-Data-Terms/u45n-7awa) and each dataset's metadata before redistributing records.

## Files

- `python/calgary_open_data_cli.py` and `node/calgary_open_data_cli.mjs`: zero-dependency CLIs with `--query`, `--dry-run`, `--output` and `--csv`
- `examples/sample-input.json` and `examples/sample-output.json`: real input and three rows from live run `yGXtSZfgokKJ5BcLY`
- `docs/starter-research.md`: live pricing, adjacent listings, source behavior and verification notes
- `schema/`: input, dataset, output and actor snapshot JSON
- `llms.txt`: compact repository map
