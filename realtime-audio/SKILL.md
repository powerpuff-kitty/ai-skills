---
name: realtime-audio
description: "Implement or review bounded audio capture, processing, transport and playback with explicit PCM formats, clocks, buffering, interruption and lifecycle evidence. Use for live audio, speech streams, DSP host integration and recording/playback reliability. Do not use for model-quality ranking alone, generic network streaming or claiming device qualification from synthetic files."
---
# Realtime Audio

## Objective and inputs

Deliver the accepted audio behavior without losing sample, time or ownership
meaning. Establish the project, capture/playback sources, format and channel layout,
device/runtime, latency and resource targets, processing/transport boundaries,
recording/retention intent and authorized checks.

## Context

Read actual host APIs, format/clock contracts and available test/device evidence.
Use [format, clock and buffer guidance](references/formats-clocks-buffers.md),
[lifecycle and speech guidance](references/lifecycle-and-speech.md), and the
[worked cases](references/worked-cases.md). Check current primary platform/provider
documentation before using concrete APIs. No capture device, cloud provider, account,
Harness layout or sibling skill is required for a source review.

## Procedure

1. **Scope sources and authorization.** Distinguish microphone, application/system
   audio, imported recording and synthetic fixture. Carry existing authorization;
   capture, persistence, uploads and third-party disclosure retain their actual scope.
   Identify which host owns permissions, consent, session control and deletion.
2. **Specify the signal contract.** Record sample representation, rate, channels and
   ordering, interleaving, frames versus samples, byte order, amplitude conventions and
   accepted non-finite/clipping behavior. Validate before mutating buffers. Conversion
   and resampling must be explicit, stateful where required and independently checked.
3. **Preserve time meaning.** Use source frame positions and monotonic session clocks.
   Keep capture, arrival, inference and playback timestamps separate. Define clock
   conversion, drift and uncertainty before comparing sources. Record gaps/discontinuities;
   never treat concatenated surviving samples as continuous acquisition time.
4. **Bound each queue and execution plane.** Separate device callbacks from blocking
   work, allocation-heavy processing, inference and network activity. Declare queue
   capacity, overflow policy, backpressure, underrun behavior and ownership. Measure
   allocation and deadline behavior where required; a lock-free claim needs evidence.
5. **Implement lifecycle and recovery.** Define start/stop, permission denial/revocation,
   device changes, interruptions, reconnect, cancellation and shutdown. Drain or discard
   buffers according to the accepted policy; settle pending work and prevent old-session
   output. For speech, keep partial/final/revised segments and speaker hypotheses distinct.
6. **Verify layers separately.** Check actual samples, channels, conversion and timelines
   with deterministic fixtures, then the actual host/device and representative audio.
   Exercise overload, gaps, cancellation and recovery. The optional
   [PCM/timeline checker](scripts/check_pcm_timeline.py) inspects a bounded PCM16 WAV and
   a recorded single-clock timeline; it performs no capture, resampling, quality scoring
   or real-time scheduling qualification. Do not infer speech quality from a tone.
7. **Report the usable result.** Deliver source/configuration, artifacts permitted by
   retention policy and the [audio record](assets/audio-record.md). State build, fixture,
   host/device, acoustic quality and sustained latency/power results separately, with
   measured distributions and conditions instead of a universal latency promise.

## Output and completion

Formats, clocks, gaps, buffer ownership and recovery behavior are explicit and the
requested layer is implemented or reviewed. Required device/acoustic checks are either
observed or specifically unavailable. Use the [acceptance cases](tests/cases.json);
source contracts and synthetic traces do not establish live audio quality or safety.
