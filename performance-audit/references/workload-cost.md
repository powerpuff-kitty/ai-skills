# Workload and operating-cost evidence

Use a bounded workload model to connect technical resource use to an operating
decision. A provider bill, a synthetic estimate and a measured benchmark are
different evidence. Do not reuse remembered prices or assume free-tier eligibility.

## Build the model

1. State the period, currency, region, account/plan and tax treatment when monetary
   estimates are requested. Establish the accepted reliability and privacy needs.
2. Model demand: active sessions, polling interval, request fan-out, cache reuse,
   payload size, execution time, storage growth, retention, retries and peak
   concurrency. Distinguish measured inputs from assumptions and unknowns.
3. Separate billable quantities: requests, CPU/duration, database activity,
   retained storage, operations, egress, observability and paid model calls. Map
   them to current dated primary pricing and applicable billing units/minimums.
   Do not add incompatible free allowances or combine peak and average workloads.
4. Calculate low/base/high scenarios and identify their main sensitivities. Leave
   a total unknown when a material component is unpriced; a partial subtotal is
   not the monthly bill. Include optional preview and recovery resources explicitly.
5. Compare a bounded change against the same workload and reliability contract.
   Measure it where feasible; label forecast savings until billing confirms them.

## Synthetic polling example

One thousand simultaneously active clients poll every 30 seconds for an eight-hour
window. This makes 960,000 client requests. A shared collector polling each of four
providers every 60 seconds makes 1,920 scheduled provider attempts before retries.
These are different request populations; sharing provider collection does not erase
the client requests. A provider limit may apply across all preview/production users.

If 2 MiB of new data is retained per day for 30 days, a full steady retention window
is 60 MiB. The first month's average retained stock depends on the ingestion
schedule; do not bill all 60 MiB for all 30 days without stating that assumption.
Object counts, revisions, metadata, backup copies and deletion lag may add costs.

No prices are supplied by this example. Use the [worksheet](../assets/workload-cost-template.csv)
with dated actual rate sources. Preserve queued retries, payment recovery, booking
deadlines and accepted data consistency while reducing idle polling or preview use.

Source patterns: [shared traffic collection](https://github.com/powerpuff-kitty/traffic-api/blob/48813ba9914f22ff6379c8ea8d8d7c8588e9c763/docs/providers.md)
and [marketplace release boundaries](https://github.com/powerpuff-kitty/lahaku/blob/fe5de74b9069168c50ca590b8901b35e755a78b5/README.md).
