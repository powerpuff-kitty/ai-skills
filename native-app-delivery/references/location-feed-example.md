# Location and live-feed delivery

This synthetic example generalizes transit and aircraft applications. It is an
acceptance design, not an observed device run.

## Contract

A map shows a measured position from 10:00, received at 10:01. A descriptive name
refresh at 10:05 changes the label only. The coordinate remains measured at 10:00.
An optional movement estimate carries its model, origin observation and prediction
time, and is visually distinguishable. A valid empty feed, missing feed and expired
observation have different states. Provider credentials remain server-side.

## Verification matrix

| Transition | Required observation |
| --- | --- |
| Permission denied, then granted | Useful manual-location state; one location subscription after grant. |
| Permission revoked while open | Capture stops; prior coordinates are not presented as a fresh fix. |
| Background, sleep or process death | Follow platform and project policy; persisted intent and actual active work remain distinct. |
| Resume with an old request pending | Late prior-generation output cannot overwrite the current location or feed. |
| Provider unavailable | Preserve permitted last-good information with age/status; do not fabricate an empty fleet. |
| Reference metadata refreshed | Measurement time and freshness do not change. |
| Prediction enabled | Label estimates; do not turn a scheduled route into a measured position. |
| Precise location reduced | Recompute affected claims using actual precision and record unsupported results. |

For native maps, verify permission UI, process restoration and map rendering on the
supported device/OS combinations. A mocked API or static screenshot covers only its
declared boundary. Record physical-device accuracy, energy and interaction evidence
only when measured. Use the existing project's provider contracts rather than adding
a second ingestion or prediction implementation to the app.

Source patterns: [Mobility native behavior](https://github.com/powerpuff-kitty/mobility-app-ios/blob/083e297664cefa071ad67d7c98966d9512110144/README.md)
and [Traffic provider timestamps](https://github.com/powerpuff-kitty/traffic-api/blob/48813ba9914f22ff6379c8ea8d8d7c8588e9c763/docs/providers.md).
