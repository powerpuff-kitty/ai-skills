# Ingestion record

## Accepted scope

- Source/provider and exact endpoint/export identity:
- Requested operation, bounds and existing authorization:
- Project contract and current state:
- Acquisition, retention, redistribution and attribution evidence:

## Data contract

| Field | Source meaning | Target meaning/unit | Null/unknown rule | Authority/revision |
| --- | --- | --- | --- | --- |
| | | | | |

- Source-qualified identity, revisions and conflict policy:
- Event/publication/receipt/first-seen/processing clocks:
- Empty/partial/unavailable/restricted/last-good behavior:

## Implementation and recovery

- Captured input identity/hash, adapter/config version, output identity:
- Paging/quotas/retries/checkpoints and transaction boundary:
- Backfill, corrections, deletion and retention:
- Recovery or rollback and preserved local work:

## Verification

| Claim | Actual command/environment | Result/evidence | Missing layer |
| --- | --- | --- | --- |
| Replay/lineage | | | |
| Storage/restart | | | |
| Live provider | | | |
| Downstream behavior | | | |

- Rejected/quarantined records and count reconciliation:
- Remaining unknowns and next bounded action:
