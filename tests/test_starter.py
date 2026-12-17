import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

import calgary_open_data_cli  # noqa: E402

RAW_ROWS = [
    {
        "id": "3rjx-4hx9",
        "owner_id": "ikwz-m2v4",
        "tableauthor_id": "ikwz-m2v4",
        "name": "Solar Projects Service",
        "description": "The Solar Projects service displays the location of solar projects within The City of Calgary.",
        "type": "interactive",
        "tableauthor_type": "interactive",
        "grants_type": "viewer",
        "category": None,
        "oid": 42774617,
        "tags": None,
        "flags": ["default", "ownerMayBeContacted"],
        "locked": False,
        "rights": ["read"],
        "source": "Calgary Open Data",
        "scraped_at": "2026-12-17T07:25:29.942490+00:00",
    },
    {
        "id": "dtv7-4cca",
        "owner_id": "ikwz-m2v4",
        "tableauthor_id": "ikwz-m2v4",
        "name": "Sustainable Infrastructure - Green Buildings",
        "description": "The Green Buildings service displays the location of buildings with verified sustainability outcomes.",
        "type": "interactive",
        "tableauthor_type": "interactive",
        "grants_type": "viewer",
        "category": "Environment",
        "oid": 42771206,
        "tags": None,
        "flags": ["default", "ownerMayBeContacted"],
        "locked": False,
        "rights": ["read"],
        "source": "Calgary Open Data",
        "scraped_at": "2026-12-17T07:25:29.942539+00:00",
    },
    {
        "id": "g9tt-m7s3",
        "owner_id": "ikwz-m2v4",
        "tableauthor_id": "ikwz-m2v4",
        "name": "Parks inside the City of Calgary",
        "description": "Parks and Open Spaces polygons filtered to publicly accessible Park locations.",
        "type": "interactive",
        "tableauthor_type": "interactive",
        "grants_type": "viewer",
        "category": "Recreation and Culture",
        "oid": 42771182,
        "tags": None,
        "flags": ["default", "ownerMayBeContacted"],
        "locked": False,
        "rights": ["read"],
        "source": "Calgary Open Data",
        "scraped_at": "2026-12-17T07:25:29.942578+00:00",
    },
]

INCOMPLETE_ROW = {
    "id": "",
    "owner_id": "owner-1",
    "tableauthor_id": "author-1",
    "name": "Draft view",
    "description": "",
    "type": "interactive",
    "tableauthor_type": "interactive",
    "grants_type": "viewer",
    "category": "",
    "oid": 1,
    "tags": None,
    "flags": [],
    "locked": "true",
    "rights": ["download"],
    "source": "Calgary Open Data",
    "scraped_at": "2026-12-17T00:00:00+00:00",
}


class CalgaryOpenDataStarterTests(unittest.TestCase):
    def test_build_input_defaults_and_clamping(self) -> None:
        self.assertEqual(calgary_open_data_cli.build_input(), {"maxResults": 3})
        self.assertEqual(calgary_open_data_cli.build_input(5000), {"maxResults": 1000})
        self.assertEqual(calgary_open_data_cli.build_input(0), {"maxResults": 1})
        self.assertEqual(calgary_open_data_cli.build_input("-4"), {"maxResults": 1})
        self.assertEqual(calgary_open_data_cli.build_input("20"), {"maxResults": 20})
        self.assertEqual(calgary_open_data_cli.build_input("not-a-number"), {"maxResults": 3})
        self.assertEqual(calgary_open_data_cli.build_input(None), {"maxResults": 3})
        self.assertEqual(
            calgary_open_data_cli.build_input(5, "  solar  "),
            {"maxResults": 5, "query": "solar"},
        )
        self.assertEqual(calgary_open_data_cli.build_input(5, "   "), {"maxResults": 5})
        self.assertEqual(calgary_open_data_cli.build_input(5, None), {"maxResults": 5})

    def test_estimate_cap_and_run_url(self) -> None:
        payload = calgary_open_data_cli.build_input(max_results=3)
        self.assertAlmostEqual(calgary_open_data_cli.estimate_cap(payload), 0.00755, places=6)
        one = calgary_open_data_cli.build_input(max_results=1)
        self.assertAlmostEqual(calgary_open_data_cli.estimate_cap(one), 0.00255, places=6)
        page = calgary_open_data_cli.build_input(max_results=20)
        self.assertAlmostEqual(calgary_open_data_cli.estimate_cap(page), 0.05005, places=6)
        schema_max = calgary_open_data_cli.build_input(max_results=1000)
        self.assertAlmostEqual(calgary_open_data_cli.estimate_cap(schema_max), 2.50005, places=6)
        self.assertAlmostEqual(
            calgary_open_data_cli.estimate_cap(payload, memory_mb=2048),
            0.00755 + 0.00005,
            places=6,
        )
        url = calgary_open_data_cli.build_run_url(max_charge_usd=0.00755, memory_mb=512)
        self.assertIn(
            "/acts/benthepythondev~calgary-open-data-scraper/run-sync-get-dataset-items?",
            url,
        )
        self.assertIn("maxTotalChargeUsd=0.00755", url)
        self.assertIn("memory=512", url)

    def test_url_helpers(self) -> None:
        row = {"id": "3rjx-4hx9"}
        self.assertEqual(
            calgary_open_data_cli.dataset_url(row),
            "https://data.calgary.ca/d/3rjx-4hx9",
        )
        self.assertEqual(
            calgary_open_data_cli.api_url(row),
            "https://data.calgary.ca/resource/3rjx-4hx9.json",
        )
        self.assertIsNone(calgary_open_data_cli.dataset_url({"id": ""}))
        self.assertIsNone(calgary_open_data_cli.dataset_url({}))
        self.assertIsNone(calgary_open_data_cli.api_url({"id": "   "}))
        self.assertIsNone(calgary_open_data_cli.api_url({}))

    def test_flag_helpers(self) -> None:
        self.assertTrue(calgary_open_data_cli.has_description({"description": "text"}))
        self.assertFalse(calgary_open_data_cli.has_description({"description": ""}))
        self.assertFalse(calgary_open_data_cli.has_description({}))
        self.assertTrue(calgary_open_data_cli.is_categorized({"category": "Environment"}))
        self.assertFalse(calgary_open_data_cli.is_categorized({"category": None}))
        self.assertTrue(calgary_open_data_cli.is_readable({"rights": ["read"]}))
        self.assertTrue(calgary_open_data_cli.is_readable({"rights": "read"}))
        self.assertTrue(calgary_open_data_cli.is_readable({"rights": "read, download"}))
        self.assertFalse(calgary_open_data_cli.is_readable({"rights": ["download"]}))
        self.assertIsNone(calgary_open_data_cli.is_readable({"rights": []}))
        self.assertIsNone(calgary_open_data_cli.is_readable({"rights": ""}))
        self.assertIsNone(calgary_open_data_cli.is_readable({}))
        self.assertIsNone(calgary_open_data_cli.bool_or_none(None))
        self.assertIsNone(calgary_open_data_cli.bool_or_none("maybe"))
        self.assertTrue(calgary_open_data_cli.bool_or_none("true"))
        self.assertFalse(calgary_open_data_cli.bool_or_none("false"))
        self.assertTrue(calgary_open_data_cli.bool_or_none(True))

    def test_normalize_rows_adds_derived_fields(self) -> None:
        rows = calgary_open_data_cli.normalize_rows(RAW_ROWS)
        self.assertEqual(len(rows), 3)
        first = rows[0]
        self.assertEqual(first["dataset_url"], "https://data.calgary.ca/d/3rjx-4hx9")
        self.assertEqual(first["api_url"], "https://data.calgary.ca/resource/3rjx-4hx9.json")
        self.assertTrue(first["has_description"])
        self.assertFalse(first["is_categorized"])
        self.assertFalse(first["is_locked"])
        self.assertTrue(first["is_readable"])
        self.assertEqual(first["records_returned"], 3)
        self.assertEqual(first["described_returned"], 3)
        self.assertEqual(first["categorized_returned"], 2)
        self.assertEqual(first["locked_returned"], 0)
        self.assertEqual(first["readable_returned"], 3)
        self.assertEqual(first["id"], "3rjx-4hx9")
        self.assertEqual(first["source"], "Calgary Open Data")
        self.assertEqual(
            rows[1]["dataset_url"],
            "https://data.calgary.ca/d/dtv7-4cca",
        )

    def test_derived_fields_handle_missing_and_invalid_values(self) -> None:
        row = calgary_open_data_cli.normalize_row(INCOMPLETE_ROW)
        self.assertIsNone(row["dataset_url"])
        self.assertIsNone(row["api_url"])
        self.assertFalse(row["has_description"])
        self.assertFalse(row["is_categorized"])
        self.assertTrue(row["is_locked"])
        self.assertFalse(row["is_readable"])
        self.assertEqual(row["records_returned"], 1)
        self.assertEqual(row["described_returned"], 0)
        self.assertEqual(row["categorized_returned"], 0)
        self.assertEqual(row["locked_returned"], 1)
        self.assertEqual(row["readable_returned"], 0)

        missing = calgary_open_data_cli.normalize_row(
            {"id": "x", "source": "Calgary Open Data", "scraped_at": "2026-12-17T00:00:00Z"}
        )
        self.assertIsNone(missing["is_locked"])
        self.assertIsNone(missing["is_readable"])
        self.assertFalse(missing["has_description"])
        self.assertFalse(missing["is_categorized"])
        self.assertEqual(missing["dataset_url"], "https://data.calgary.ca/d/x")

        string_rights = calgary_open_data_cli.normalize_row(
            {**INCOMPLETE_ROW, "rights": "read", "locked": "false", "category": "Other"}
        )
        self.assertTrue(string_rights["is_readable"])
        self.assertFalse(string_rights["is_locked"])
        self.assertTrue(string_rights["is_categorized"])

        self.assertEqual(calgary_open_data_cli.normalize_rows([]), [])
        stats = calgary_open_data_cli.run_stats([])
        self.assertEqual(stats["records_returned"], 0)
        self.assertIn("0 dataset records", calgary_open_data_cli.summarize([]))

    def test_summarize_counts_flags(self) -> None:
        rows = calgary_open_data_cli.normalize_rows(
            [RAW_ROWS[0], {**RAW_ROWS[1], "locked": True, "rights": []}]
        )
        self.assertEqual(
            calgary_open_data_cli.summarize(rows),
            "2 dataset record(s), 2 described, 1 categorized, 1 locked",
        )
        rows = calgary_open_data_cli.normalize_rows(RAW_ROWS)
        self.assertEqual(
            calgary_open_data_cli.summarize(rows),
            "3 dataset record(s), 3 described, 2 categorized, 0 locked",
        )

    def test_csv_output_keeps_all_columns(self) -> None:
        rows = calgary_open_data_cli.normalize_rows([RAW_ROWS[0], INCOMPLETE_ROW])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "datasets.csv"
            calgary_open_data_cli.write_csv(rows, str(path))
            with path.open(encoding="utf-8") as handle:
                out = list(csv.DictReader(handle))
        self.assertEqual(len(out), 2)
        self.assertEqual(list(out[0].keys()), calgary_open_data_cli.CSV_COLUMNS)
        self.assertEqual(out[0]["id"], "3rjx-4hx9")
        self.assertEqual(out[0]["is_locked"], "false")
        self.assertEqual(out[0]["rights"], "read")
        self.assertEqual(out[1]["dataset_url"], "")
        self.assertEqual(out[1]["is_locked"], "true")
        self.assertEqual(out[1]["is_readable"], "false")

    def test_python_cli_dry_run(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "python/calgary_open_data_cli.py",
                "--max-results",
                "3",
                "--dry-run",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["input"], {"maxResults": 3})
        self.assertAlmostEqual(payload["max_total_charge_usd"], 0.00755, places=6)
        self.assertAlmostEqual(payload["estimated_max_charge_usd"], 0.00755, places=6)
        self.assertIn("memory=512", payload["url"])
        self.assertIn("maxTotalChargeUsd=0.00755", payload["url"])

        custom = subprocess.run(
            [
                sys.executable,
                "python/calgary_open_data_cli.py",
                "--query",
                "solar",
                "--max-results",
                "20",
                "--max-charge",
                "0.06",
                "--dry-run",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        out = json.loads(custom.stdout)
        self.assertEqual(out["input"], {"maxResults": 20, "query": "solar"})
        self.assertAlmostEqual(out["max_total_charge_usd"], 0.06, places=6)
        self.assertAlmostEqual(out["estimated_max_charge_usd"], 0.05005, places=6)

    def test_cli_invalid_input_exits_nonzero(self) -> None:
        py = subprocess.run(
            [sys.executable, "python/calgary_open_data_cli.py", "--memory", "64", "--dry-run"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(py.returncode, 2)
        self.assertIn("Input error", py.stderr)
        node = subprocess.run(
            ["node", "node/calgary_open_data_cli.mjs", "--max-charge", "0", "--dry-run"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(node.returncode, 2)
        self.assertIn("Input error", node.stderr)
        node_unknown = subprocess.run(
            ["node", "node/calgary_open_data_cli.mjs", "--unknown", "--dry-run"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(node_unknown.returncode, 2)
        self.assertIn("Input error", node_unknown.stderr)

    def test_node_cli_dry_run(self) -> None:
        result = subprocess.run(
            [
                "node",
                "node/calgary_open_data_cli.mjs",
                "--max-results",
                "3",
                "--dry-run",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["input"], {"maxResults": 3})
        self.assertAlmostEqual(payload["max_total_charge_usd"], 0.00755, places=6)
        self.assertIn("memory=512", payload["url"])

    def test_python_and_node_dry_run_agree(self) -> None:
        args = [
            "--query",
            "solar",
            "--max-results",
            "20",
            "--max-charge",
            "0.06",
            "--timeout",
            "120",
            "--dry-run",
        ]
        py = subprocess.run(
            [sys.executable, "python/calgary_open_data_cli.py", *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        node = subprocess.run(
            ["node", "node/calgary_open_data_cli.mjs", *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(json.loads(py.stdout), json.loads(node.stdout))

    def test_sample_output_and_snapshot_contract(self) -> None:
        sample = json.loads((ROOT / "examples/sample-output.json").read_text(encoding="utf-8"))
        expected = calgary_open_data_cli.normalize_rows(
            [
                {key: value for key, value in row.items() if key in calgary_open_data_cli.ACTOR_FIELDS}
                for row in sample
            ]
        )
        self.assertEqual(sample, expected)
        sample_input = json.loads((ROOT / "examples/sample-input.json").read_text(encoding="utf-8"))
        self.assertEqual(sample_input, {"maxResults": 3})
        snapshot = json.loads((ROOT / "schema/actor-snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual(snapshot["actor"]["id"], "d1OnvHLm1Dp47ARt0")
        self.assertEqual(snapshot["actor"]["fullName"], "benthepythondev/calgary-open-data-scraper")
        self.assertAlmostEqual(
            snapshot["pricing"]["apify-default-dataset-item"]["FREE"],
            0.0025,
            places=6,
        )
        self.assertAlmostEqual(
            snapshot["pricing"]["apify-actor-start"]["FREE"],
            0.00005,
            places=6,
        )
        self.assertEqual(snapshot["sampleRun"]["runId"], "yGXtSZfgokKJ5BcLY")
        self.assertEqual(snapshot["sampleRun"]["datasetId"], "0SqosFuyQ7SSismLh")
        self.assertEqual(snapshot["defaultRunOptions"]["memoryMbytes"], 512)

    def test_schema_copies_are_valid(self) -> None:
        input_schema = json.loads((ROOT / "schema/input-schema.json").read_text(encoding="utf-8"))
        self.assertEqual(input_schema["properties"]["maxResults"]["default"], 3)
        self.assertEqual(input_schema["properties"]["maxResults"]["maximum"], 1000)
        self.assertEqual(input_schema["properties"]["query"]["default"], "")
        dataset_schema = json.loads((ROOT / "schema/dataset-schema.json").read_text(encoding="utf-8"))
        fields = dataset_schema["views"]["overview"]["transformation"]["fields"]
        self.assertEqual(
            fields,
            [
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
            ],
        )
        output_schema = json.loads((ROOT / "schema/output-schema.json").read_text(encoding="utf-8"))
        self.assertIn("results", output_schema["properties"])

    def test_readme_and_skill_contract(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "https://apify.com/benthepythondev/calgary-open-data-scraper",
            "python/calgary_open_data_cli.py",
            "node/calgary_open_data_cli.mjs",
            "maxTotalChargeUsd",
            "maxResults",
            "data.calgary.ca",
            "dataset_url",
            "api_url",
            "is_readable",
            "query",
        ):
            self.assertIn(needle, readme)
        skill = (ROOT / "skills/calgary-open-data-scraper-starter/SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertTrue(skill.startswith("---\nname: calgary-open-data-scraper-starter\n"))
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("Calgary Open Data Scraper", llms)
        self.assertIn("maxResults", llms)
        self.assertIn("data.calgary.ca", llms)
        self.assertIn("dataset_url", llms)
        self.assertIn("api_url", llms)


if __name__ == "__main__":
    unittest.main()
