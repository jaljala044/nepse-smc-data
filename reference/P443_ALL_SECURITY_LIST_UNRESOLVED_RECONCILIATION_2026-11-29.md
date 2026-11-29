# P4.43 continuation — unresolved identity triage vs all-security list (2026-11-29)

Work package #36 progress on `p443-global-integrity-audit` (PR #80).

## What changed

The 26 `NO_CURRENT_SNAPSHOT_HISTORICAL_IDENTITY_UNRESOLVED` symbols from
`reference/P443_UNCOVERED_REPEAT_SYMBOL_IDENTITY_TRIAGE_2026-11-27.csv` were
reconciled against a new official capture: **`/api/nots/security?nonDelisted=false`**
returns 941 records (546 A / 365 D / 27 S / 3 I) versus the 573 active-only
records used by the 2026-11-25 audit.

### Evidence

- `tools/capture_nepse_all_security_list.py` — raw-byte-preserving capture
- `reference/nepse_all_security_list_2026-11-29/nepse_official_all_security_list_2026-11-29.raw.json`
  — 143,895 bytes, SHA256 `8ce294643680974b1d2db439570c21438358c51f310d2e1e2a7029fbbe3a76d1`,
  HTTP 200, origin verified `nepalstock.com.np`, retrieved 2026-11-29T03:04:36Z
- `tools/reconcile_p443_unresolved_symbols_all_security_list.py`
- `reference/P443_UNRESOLVED_SYMBOLS_ALL_SECURITY_LIST_RECONCILIATION_2026-11-29.{json,csv}`

## Result

| Disposition | Count |
|---|---|
| OFFICIAL_ALL_SECURITY_LIST_MATCH_CANDIDATE | **22** |
| UNRESOLVED_NOT_IN_ALL_SECURITY_LIST | 4 |

All 22 matches are `activeStatus: D` (delisted) — exactly the population the
active-only endpoint omitted. Filename-encoded debentures resolved literally:
`GBD80~2F81` → official symbol `GBD80/81` (id 2840), `NICD83~2F84` → `NICD83/84`
(id 2868). Mutual funds, promoter shares, debentures and delisted laghutitta
predecessors (JALPA→8038, MKLB→4955, MMFDB→682, SABSL→2843, SAMAJ→4965) all
matched.

### Still unresolved (4) — remain HOLD/UNKNOWN

`KLBSL`, `KLBSLP`, `NLBBL`, `SDLBSL` — absent even from the 941-record list.
These are the known merger predecessors (KLBSL→MATRI, SABSL/SDLBSL→SMPDA,
NLBBL→NMLBBL edges already documented). They likely predate NEPSE's digital
security registry. Per queue guardrails, the successor edges stay
current-identity links only; no predecessor IDs or effective dates are
asserted.

## Guardrails preserved

- Match = candidate identity link only; no effective dates, no predecessor
  history, no dedup, no promotion, no hold release.
- `promotion_allowed: false` recorded in the reconciliation output.
- Raw bytes + SHA256 preserved; tokens never written.

## Remaining for #36

Effective-date evidence for the 22 matched IDs (listing/delisting dates) would
require dated lifecycle notices or archived security lists — the all-security
endpoint returns no date fields. The four merger predecessors need pre-registry
evidence (physical listing records or dated notices).
