#!/usr/bin/env python3
"""Capture NEPSE's all-security list (including inactive/delisted) as raw evidence.

GET /api/nots/security?nonDelisted=false returns every security record the
exchange system knows, including activeStatus 'D' (delisted/inactive) rows that
the default non-delisted listing omits. The default endpoint used by the
2026-11-25 audit returned 573 records; this endpoint returns ~941.

Raw response bytes are preserved before parsing. Authentication tokens are
never written to disk. Requires the `nepse_client` package (or equivalent
NEPSE API client) for its short-lived token/payload flow.
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ENDPOINT_PATH = "/api/nots/security"
SOURCE_URL = "https://nepalstock.com.np" + ENDPOINT_PATH + "?nonDelisted=false"
OFFICIAL_HOSTS = {"nepalstock.com.np", "www.nepalstock.com.np", "newweb.nepalstock.com"}


def capture(output_dir: Path) -> dict:
    from nepse_client import NepseClient

    output_dir.mkdir(parents=True, exist_ok=True)
    client = NepseClient(timeout=60.0)
    captured = {}

    def save_response(response):
        parsed = urlparse(str(response.url))
        if parsed.path.rstrip("/") != ENDPOINT_PATH:
            return
        response.read()
        captured["item"] = {
            "url": str(response.url),
            "status": response.status_code,
            "headers": {
                key: response.headers.get(key)
                for key in ("date", "content-type", "content-length", "server")
                if response.headers.get(key) is not None
            },
            "body": response.content,
            "origin_verified": (
                parsed.scheme == "https"
                and parsed.hostname in OFFICIAL_HOSTS
                and parsed.port in (None, 443)
            ),
        }

    client.client.event_hooks["response"].append(save_response)
    request_error = None
    try:
        client.requestGETAPI(url=ENDPOINT_PATH + "?nonDelisted=false")
    except Exception as exc:
        request_error = {"type": type(exc).__name__, "message": str(exc)[:300]}
    finally:
        client.close()

    item = captured.get("item")
    if item is None:
        raise RuntimeError(f"no response captured for {ENDPOINT_PATH}: {request_error}")

    body = item["body"]
    sha = hashlib.sha256(body).hexdigest()
    raw_name = "nepse_official_all_security_list_2026-11-29.raw.json"
    (output_dir / raw_name).write_bytes(body)

    records = None
    try:
        records = json.loads(body)
    except Exception:
        pass
    row_count = len(records) if isinstance(records, list) else None
    status_counts = {}
    if isinstance(records, list):
        for row in records:
            if isinstance(row, dict):
                status_counts[row.get("activeStatus")] = status_counts.get(row.get("activeStatus"), 0) + 1

    report = {
        "source_id": "NEPSE_OFFICIAL_ALL_SECURITY_LIST",
        "endpoint_path": ENDPOINT_PATH,
        "query": "nonDelisted=false",
        "source_url": SOURCE_URL,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "request_url": item["url"],
        "http_status": item["status"],
        "response_headers": item["headers"],
        "response_bytes": len(body),
        "response_sha256": sha,
        "origin_verified": item["origin_verified"],
        "record_count": row_count,
        "active_status_counts": status_counts,
        "request_error": request_error,
        "raw_file": raw_name,
        "promotion_allowed": False,
        "policy": "raw primary-source capture only; identity mappings require dated lifecycle evidence before use",
    }
    (output_dir / "all_security_list_capture_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (output_dir / "SHA256SUMS").write_text(f"{sha}  {raw_name}\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = capture(args.output_dir)
    print(json.dumps({k: report[k] for k in (
        "source_id", "retrieved_at_utc", "http_status", "response_bytes",
        "response_sha256", "record_count", "active_status_counts", "origin_verified")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
