#!/usr/bin/env python3
"""Reconcile P4.43 unresolved identity-triage symbols against the all-security list.

The 2026-11-25 official security-list audit used /api/nots/security?nonDelisted=true
(573 records, active only). The 2026-11-29 all-security capture
(nonDelisted=false, 941 records) adds 365 delisted ('D'), 27 suspended ('S') and
3 inactive ('I') records — the population the 26 NO_CURRENT_SNAPSHOT symbols
belong to.

Output is review evidence only: an official ID+symbol match is a *candidate*
identity link. It does not establish historical validity intervals, predecessor
IDs, or effective dates, and does not release any HOLD/quarantine.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

TRIAGE_SYMBOLS = [
    "CMF1", "CMF2", "GBD80~2F81", "HBLD83", "JALPA", "KLBSL", "KLBSLP", "LEMF",
    "MKLB", "MMFDB", "NIBD2082", "NICAD8182", "NICAD8283", "NICD83~2F84",
    "NICGF", "NLBBL", "NMB50", "SABSL", "SAEF", "SAMAJ", "SBLD2082", "SBLD83",
    "SDLBSL", "SFCL", "SFCLP", "SRD80",
]

# Filename-encoded candidates observed in OHLCV filenames (~2F decodes to '/').
ENCODED_VARIANTS = {
    "GBD80~2F81": ["GBD80", "GBD81", "GBD80/81"],
    "NICD83~2F84": ["NICD83", "NICD84", "NICD83/84"],
}


def reconcile(triage_csv: Path, raw_json: Path) -> dict:
    records = json.loads(raw_json.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("all-security raw file must contain a JSON list")
    by_symbol = {}
    for row in records:
        if isinstance(row, dict) and row.get("symbol"):
            by_symbol[row["symbol"]] = row

    triage = {r["symbol"]: r for r in csv.DictReader(triage_csv.open(encoding="utf-8-sig", newline=""))}
    results = []
    for symbol in TRIAGE_SYMBOLS:
        row = triage.get(symbol, {})
        candidates = [symbol] + ENCODED_VARIANTS.get(symbol, [])
        match = None
        matched_via = None
        for cand in candidates:
            if cand in by_symbol:
                match = by_symbol[cand]
                matched_via = cand
                break
        if match is None:
            results.append({
                "symbol": symbol,
                "disposition": "UNRESOLVED_NOT_IN_ALL_SECURITY_LIST",
                "candidate_symbols_checked": candidates,
                "official_security_id": "",
                "official_security_name": "",
                "official_active_status": "",
                "prior_triage_class": row.get("triage_class", ""),
                "evidence_note": "Absent from 941-record official all-security list; likely pre-digital-record merger predecessor or non-security instrument code. Remains HOLD/UNKNOWN.",
            })
        else:
            results.append({
                "symbol": symbol,
                "disposition": "OFFICIAL_ALL_SECURITY_LIST_MATCH_CANDIDATE",
                "candidate_symbols_checked": candidates,
                "matched_symbol": matched_via,
                "official_security_id": match.get("id"),
                "official_security_name": match.get("securityName") or match.get("name") or "",
                "official_active_status": match.get("activeStatus"),
                "prior_triage_class": row.get("triage_class", ""),
                "evidence_note": "Exact symbol match in official all-security list (nonDelisted=false). Delisted/inactive status expected. Candidate link only: no effective dates, predecessor IDs, or historical validity established.",
            })

    counts = {}
    for r in results:
        counts[r["disposition"]] = counts.get(r["disposition"], 0) + 1
    return {
        "source_raw_sha256": hashlib.sha256(raw_json.read_bytes()).hexdigest(),
        "source_record_count": len(records),
        "triage_symbols": len(TRIAGE_SYMBOLS),
        "disposition_counts": counts,
        "results": results,
        "promotion_allowed": False,
        "policy": "official ID match is a candidate identity link only; no historical validity, promotion, dedup or hold release",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--triage-csv", type=Path, required=True)
    parser.add_argument("--all-security-raw", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-csv", type=Path, required=True)
    args = parser.parse_args()

    report = reconcile(args.triage_csv, args.all_security_raw)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    fields = ["symbol", "disposition", "matched_symbol", "official_security_id",
              "official_security_name", "official_active_status", "prior_triage_class",
              "candidate_symbols_checked", "evidence_note"]
    with args.output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in report["results"]:
            row = dict(row)
            row["candidate_symbols_checked"] = ";".join(row["candidate_symbols_checked"])
            writer.writerow(row)
    print(json.dumps({"triage_symbols": report["triage_symbols"],
                      "disposition_counts": report["disposition_counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
