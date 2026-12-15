# Agent 8 — T13 hardened scanner package handoff

This directory contains a base64-segmented ZIP of the Agent 1 L5 hardened external-drive inventory scanner. Each segment is a plain-text file; the ZIP is not split into independently extractable archives.

## Reconstruct on the owner-authorized Mac

From a checkout of this branch, run:

```bash
cd tools/agent1_t13
cat package.zip.b64.part01 \
    package.zip.b64.part02 \
    package.zip.b64.part02_tail \
    package.zip.b64.part03 \
    package.zip.b64.part04 \
    package.zip.b64.part05 \
    package.zip.b64.part06 \
    package.zip.b64.part07 \
    package.zip.b64.part08 | base64 -D > NEPSE_DRIVE_INVENTORY_T13_HARDENED.zip
```

On Linux, use `base64 -d` instead of macOS `base64 -D`.

Expected reconstructed archive SHA-256:

`8e051e43d9ced36a9dcb41939129f62ad0d15c6d7ac897e979c59dc25f5a2f02`

Verify before extraction:

```bash
shasum -a 256 NEPSE_DRIVE_INVENTORY_T13_HARDENED.zip
unzip -t NEPSE_DRIVE_INVENTORY_T13_HARDENED.zip
mkdir -p /Volumes/Untitled\ 2/NEPSE/tools/agent1_t13
unzip -n NEPSE_DRIVE_INVENTORY_T13_HARDENED.zip -d /Volumes/Untitled\ 2/NEPSE/tools/agent1_t13
cd /Volumes/Untitled\ 2/NEPSE/tools/agent1_t13
python3 -m py_compile nepse_drive_inventory.py test_nepse_drive_inventory.py
python3 -m unittest -v test_nepse_drive_inventory
```

Expected synthetic test result: **24/24 passed**. This result was reproduced by ChatGPT on the package before upload; Agent 8 should independently repeat it after reconstruction.

## Before any physical scan

The scanner is read-only during inventory and is limited to:

- `/Volumes/Untitled 2/NEPSE/`
- `/Volumes/Untitled 2/NEPSE RAW DATA/`

It requires explicit `--workspace-exclude` and a hash-bound `--protected-manifest` declaring at least two distinct immutable release generations. The current `nepse-protected-sources/v1` adapter is provisional: the referenced producer commit `6b2f305a` could not be resolved from the connected GitHub sources during preparation. **Do not scan the external drive until Agent 8 verifies the actual producer manifest and maps or updates the adapter using real source hashes.** No hash may be invented.

Use the README inside the ZIP for CLI commands, pause/resume, report generation, ExFAT reporting, cleanup approval, quarantine recovery and restoration. Do not start a full scan while critical import/application integration tasks are running. No quarantine or cleanup is approved by this handoff.

## Package verification metadata

- ZIP SHA-256: `8e051e43d9ced36a9dcb41939129f62ad0d15c6d7ac897e979c59dc25f5a2f02`
- Test suite: 24 synthetic tests
- Additional dependencies: Python standard library only
- Physical drive scan: not performed
- Local project database: not accessed
- Deletion / quarantine / production promotion: not performed
- Project guardrails: `admitted_records=0`; production AI/BUY disabled; $0 expenditure

The nine segment files have been read back from GitHub and their individual Git blob SHA-1 values match the expected local segment contents. Agent 8 must still verify the reconstructed ZIP SHA-256 before extraction.
