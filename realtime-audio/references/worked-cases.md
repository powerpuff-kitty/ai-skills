# Worked audio cases

All bundled data is synthetic. These examples adapt engineering patterns without
claiming that the source products or this skill have passed physical-device trials.

## Case A: captioning two sources

A caption application receives microphone and system-audio frames. Each source has
its own rate and capture clock. Preserve source-labelled spans, per-source gaps and
caption revisions. Compare overlap only after a measured clock mapping with explicit
uncertainty. A processor reset or device switch creates a discontinuity; do not
silently align the next sample to the previous session. Test denied/revoked access,
one source failing, cancellation during inference and late caption callbacks.

The bundled helper can inspect each converted PCM16 stream separately. It deliberately
returns unavailable for cross-clock records rather than reporting a fabricated latency.
A file-based transcription score does not qualify live capture, routing or speaker
identity. Retain only the permitted recording/diagnostic data.

## Case B: embedded DSP feeding a bounded transport

A device callback provides interleaved stereo frames. Validate the format before the
processor writes, preserve state across blocks and feed a bounded worker queue.
The selected policy drops a complete block under overload and records its source-frame
span. The WAV contains retained samples; the timeline contains retained and dropped
intervals. A file with sixteen delivered frames and four gap frames spans twenty
capture frames. Removing the gap or collapsing the capture span must fail evidence
reconciliation. Conversion, codec behavior and real-device scheduling need additional
checks beyond this fixture.

## Source provenance

- [Audio Core status/contracts](https://github.com/powerpuff-kitty/audio-core/blob/a25d60d5e465c68c5c41897f084618edc15db1b1/README.md): format validation, bounded routing and distinction between contract helpers, inference and hardware qualification.
- [Hioru source-labelled captioning](https://github.com/powerpuff-kitty/hioru/blob/f4ef0b5710ab98ceae7f9cc28fca20070e374132/README.md): session capture spans, clock uncertainty, ephemeral captions and separate file/device evidence.

Their historical platform limits and implementation status remain scoped to those
revisions. Concrete device APIs and model terms must be rechecked for the target task.
