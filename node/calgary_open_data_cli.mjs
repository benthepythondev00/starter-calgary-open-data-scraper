#!/usr/bin/env node
// Zero-dependency CLI starter for the Calgary Open Data Scraper Apify Actor.
//
// Usage:
//   export APIFY_TOKEN="apify_api_..."
//   node node/calgary_open_data_cli.mjs
//   node node/calgary_open_data_cli.mjs --query solar --max-results 20
//   node node/calgary_open_data_cli.mjs --max-results 20 --csv datasets.csv
//   node node/calgary_open_data_cli.mjs --dry-run

import { writeFileSync } from "node:fs";

const ACTOR_ID = "benthepythondev~calgary-open-data-scraper";
const API_BASE = "https://api.apify.com/v2";
const PRODUCT_URL = "https://apify.com/benthepythondev/calgary-open-data-scraper";
const TOKEN_URL = "https://console.apify.com/settings/integrations";
const DATASET_PAGE_BASE = "https://data.calgary.ca/d/";
const RESOURCE_API_BASE = "https://data.calgary.ca/resource/";
const DEFAULT_MAX_RESULTS = 3;
const MAX_RESULTS_LIMIT = 1000;
const START_EVENT_USD = 0.00005;
const RESULT_EVENT_USD = 0.0025;
const DEFAULT_MEMORY_MB = 512;
const MIN_MEMORY_MB = 512;
const MAX_MEMORY_MB = 1024;

const ACTOR_FIELDS = [
  "id",
  "owner_id",
  "tableauthor_id",
  "name",
  "description",
  "type",
  "tableauthor_type",
  "grants_type",
  "category",
  "oid",
  "tags",
  "flags",
  "locked",
  "rights",
  "source",
  "scraped_at",
];

const DERIVED_FIELDS = [
  "dataset_url",
  "api_url",
  "has_description",
  "is_categorized",
  "is_locked",
  "is_readable",
  "records_returned",
  "described_returned",
  "categorized_returned",
  "locked_returned",
  "readable_returned",
];

const CSV_COLUMNS = [...ACTOR_FIELDS, ...DERIVED_FIELDS];

function parseInteger(value) {
  if (value === null || value === undefined || typeof value === "boolean") return null;
  if (typeof value === "number") {
    if (!Number.isFinite(value)) return null;
    return Math.trunc(value);
  }
  if (typeof value === "string") {
    const text = value.trim();
    if (/^[+-]?\d+$/.test(text)) return Number.parseInt(text, 10);
  }
  return null;
}

function normalizeQuery(value) {
  return typeof value === "string" ? value.trim() : "";
}

function buildInput(maxResults = DEFAULT_MAX_RESULTS, query = "") {
  const parsed = parseInteger(maxResults);
  const maxInt = parsed === null ? DEFAULT_MAX_RESULTS : parsed;
  const payload = { maxResults: Math.max(1, Math.min(MAX_RESULTS_LIMIT, maxInt)) };
  const text = normalizeQuery(query);
  if (text) payload.query = text;
  return payload;
}

function maxRows(actorInput) {
  const limit = parseInteger(actorInput.maxResults);
  if (limit === null) return 0;
  return Math.min(Math.max(0, limit), MAX_RESULTS_LIMIT);
}

function estimateCap(actorInput, memoryMb = DEFAULT_MEMORY_MB) {
  const rows = maxRows(actorInput);
  const startEvents = Math.max(1, Math.ceil(Number(memoryMb) / 1024));
  return Number((startEvents * START_EVENT_USD + rows * RESULT_EVENT_USD).toFixed(6));
}

function buildRunUrl(maxChargeUsd = null, timeoutSecs = null, memoryMb = null, apiBase = API_BASE) {
  const params = new URLSearchParams();
  if (maxChargeUsd !== null) params.set("maxTotalChargeUsd", Number(maxChargeUsd).toFixed(5));
  if (timeoutSecs !== null) params.set("timeout", String(parseInteger(timeoutSecs)));
  if (memoryMb !== null) params.set("memory", String(parseInteger(memoryMb)));
  const query = params.toString();
  return `${apiBase}/acts/${ACTOR_ID}/run-sync-get-dataset-items${query ? `?${query}` : ""}`;
}

function text(value) {
  if (typeof value === "string" && value.trim()) return value.trim();
  return null;
}

function datasetUrl(row) {
  const identifier = text(row?.id);
  if (identifier === null) return null;
  return `${DATASET_PAGE_BASE}${encodeURIComponent(identifier)}`;
}

function apiUrl(row) {
  const identifier = text(row?.id);
  if (identifier === null) return null;
  return `${RESOURCE_API_BASE}${encodeURIComponent(identifier)}.json`;
}

function hasDescription(row) {
  return text(row?.description) !== null;
}

function isCategorized(row) {
  return text(row?.category) !== null;
}

function boolOrNull(value) {
  if (value === null || value === undefined) return null;
  if (typeof value === "boolean") return value;
  if (typeof value === "number") return Boolean(value);
  if (typeof value === "string") {
    const lowered = value.trim().toLowerCase();
    if (!lowered) return null;
    if (["true", "1", "yes"].includes(lowered)) return true;
    if (["false", "0", "no"].includes(lowered)) return false;
    return null;
  }
  return null;
}

function isReadable(row) {
  const value = row?.rights;
  if (value === null || value === undefined) return null;
  let parts = [];
  if (typeof value === "string") {
    const trimmed = value.trim();
    if (!trimmed) return null;
    parts = trimmed
      .split(/[,;\s]+/)
      .map((part) => part.trim().toLowerCase())
      .filter(Boolean);
  } else if (Array.isArray(value)) {
    parts = value.map((part) => String(part).trim().toLowerCase()).filter(Boolean);
  } else {
    return null;
  }
  if (!parts.length) return null;
  return parts.includes("read");
}

function rowFields(row) {
  return {
    dataset_url: datasetUrl(row),
    api_url: apiUrl(row),
    has_description: hasDescription(row),
    is_categorized: isCategorized(row),
    is_locked: boolOrNull(row?.locked),
    is_readable: isReadable(row),
  };
}

function runStats(rows) {
  return {
    records_returned: rows.length,
    described_returned: rows.filter((row) => hasDescription(row)).length,
    categorized_returned: rows.filter((row) => isCategorized(row)).length,
    locked_returned: rows.filter((row) => boolOrNull(row?.locked) === true).length,
    readable_returned: rows.filter((row) => isReadable(row) === true).length,
  };
}

function normalizeRows(rows) {
  const normalized = [];
  for (const row of rows) {
    if (row === null || typeof row !== "object" || Array.isArray(row)) continue;
    normalized.push({ ...row, ...rowFields(row) });
  }
  const stats = runStats(normalized);
  return normalized.map((row) => ({ ...row, ...stats }));
}

function csvCell(value) {
  if (value === null || value === undefined) return "";
  if (typeof value === "boolean") return value ? "true" : "false";
  if (Array.isArray(value)) {
    return value.filter((item) => item !== null && item !== undefined).map(csvCell).join("; ");
  }
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

function csvValue(value) {
  const cell = csvCell(value);
  if (/[",\r\n]/.test(cell)) return `"${cell.replaceAll('"', '""')}"`;
  return cell;
}

function writeCsv(rows, path) {
  const lines = [CSV_COLUMNS.join(",")];
  for (const row of rows) {
    lines.push(CSV_COLUMNS.map((column) => csvValue(row[column])).join(","));
  }
  writeFileSync(path, `${lines.join("\n")}\n`, "utf8");
}

function summarize(rows) {
  if (!rows.length) return "0 dataset records returned";
  const stats = runStats(rows);
  return (
    `${stats.records_returned} dataset record(s), ` +
    `${stats.described_returned} described, ` +
    `${stats.categorized_returned} categorized, ` +
    `${stats.locked_returned} locked`
  );
}

function printHelp() {
  console.log(
    [
      "Browse Calgary Open Data catalogue records with the Calgary Open Data Scraper Apify Actor.",
      "",
      "Options:",
      "  --query TEXT         Optional case-insensitive filter within the fetched records",
      "  --max-results N      Maximum records saved by the Actor, 1-1000 (default 3)",
      "  --max-charge USD     Apify maxTotalChargeUsd cap; defaults to the computed worst case",
      "  --timeout SECS       Apify run timeout in seconds",
      "  --memory MB          Apify run memory in MB, 512-1024 (default 512)",
      "  --token TOKEN        Apify token (default: APIFY_TOKEN environment variable)",
      "  --output FILE        Write the full JSON rows to this file",
      "  --csv FILE           Write a flat CSV to this file",
      "  --dry-run            Print the request without calling Apify",
      "",
      `Actor page: ${PRODUCT_URL}`,
    ].join("\n"),
  );
}

function fail(message) {
  console.error(`Input error: ${message}`);
  process.exit(2);
}

function parseArgs(argv) {
  const args = {
    query: "",
    maxResults: DEFAULT_MAX_RESULTS,
    maxCharge: null,
    timeout: null,
    memory: DEFAULT_MEMORY_MB,
    token: null,
    output: null,
    csvPath: null,
    dryRun: false,
  };
  const valueFlags = new Map([
    ["--query", "query"],
    ["--max-results", "maxResults"],
    ["--max-charge", "maxCharge"],
    ["--timeout", "timeout"],
    ["--memory", "memory"],
    ["--token", "token"],
    ["--output", "output"],
    ["--csv", "csvPath"],
  ]);
  for (let i = 0; i < argv.length; i += 1) {
    const item = argv[i];
    if (item === "--dry-run") {
      args.dryRun = true;
      continue;
    }
    if (item === "--help" || item === "-h") {
      printHelp();
      process.exit(0);
    }
    if (!valueFlags.has(item)) fail(`unknown option ${item}`);
    const key = valueFlags.get(item);
    i += 1;
    if (i >= argv.length) fail(`${item} requires a value`);
    const raw = argv[i];
    if (["maxResults", "timeout", "memory"].includes(key)) {
      if (!/^-?\d+$/.test(raw)) fail(`${item} requires an integer`);
      args[key] = Number.parseInt(raw, 10);
    } else if (key === "maxCharge") {
      const num = Number(raw);
      if (!Number.isFinite(num)) fail(`${item} requires a number`);
      args[key] = num;
    } else {
      args[key] = raw;
    }
  }
  return args;
}

async function fetchRows(actorInput, token, maxChargeUsd, timeoutSecs, memoryMb) {
  const url = buildRunUrl(maxChargeUsd, timeoutSecs, memoryMb);
  let response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
        "User-Agent": "starter-calgary-open-data-scraper/1.0",
      },
      body: JSON.stringify(actorInput),
    });
  } catch (error) {
    throw new Error(`Could not reach the Apify API: ${error.message}`);
  }
  const body = await response.text();
  if (!response.ok) {
    throw new Error(`Apify API returned HTTP ${response.status}: ${body.slice(0, 500)}`);
  }
  let payload;
  try {
    payload = JSON.parse(body);
  } catch (error) {
    throw new Error(`Unexpected response from the Apify API: ${body.slice(0, 500)}`);
  }
  if (!Array.isArray(payload)) {
    throw new Error(`Unexpected response from the Apify API: ${body.slice(0, 500)}`);
  }
  return payload;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.memory < MIN_MEMORY_MB || args.memory > MAX_MEMORY_MB) {
    fail(`--memory must be between ${MIN_MEMORY_MB} and ${MAX_MEMORY_MB}`);
  }
  const payload = buildInput(args.maxResults, args.query);
  const computedCap = estimateCap(payload, args.memory);
  const cap = args.maxCharge !== null ? args.maxCharge : computedCap;
  if (!(cap > 0)) fail("--max-charge must be greater than 0");
  const url = buildRunUrl(cap, args.timeout, args.memory);
  if (args.dryRun) {
    console.log(
      JSON.stringify(
        {
          url,
          input: payload,
          max_total_charge_usd: cap,
          estimated_max_charge_usd: computedCap,
          estimated_max_rows: maxRows(payload),
        },
        null,
        2,
      ),
    );
    return;
  }
  const token = args.token || process.env.APIFY_TOKEN || "";
  if (!token) {
    console.error(
      `Missing APIFY_TOKEN. Get a free token at ${TOKEN_URL} and export APIFY_TOKEN.`,
    );
    process.exit(2);
  }
  let rows;
  try {
    rows = await fetchRows(payload, token, cap, args.timeout, args.memory);
  } catch (error) {
    console.error(error.message);
    process.exit(1);
  }
  const normalized = normalizeRows(rows);
  if (args.output) {
    writeFileSync(args.output, `${JSON.stringify(normalized, null, 2)}\n`, "utf8");
  }
  if (args.csvPath) {
    writeCsv(normalized, args.csvPath);
  }
  if (args.output || args.csvPath) {
    console.error(summarize(normalized));
    if (args.output) console.error(`JSON: ${args.output}`);
    if (args.csvPath) console.error(`CSV: ${args.csvPath}`);
  } else {
    console.log(JSON.stringify(normalized, null, 2));
  }
}

await main();
