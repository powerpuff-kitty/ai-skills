# Timestamped speech stream assessment

**Readiness: not accepted as a reliable timestamped speech stream.** The checker exits **1** with `Source frame span differs from accepted acquisition interval`. The WAV and recorded data blocks account for 16 frames, but the declared acquisition interval contains 20. The signal is also too short and unrepresentative to establish speech quality.

## Scope and evidence

This is a read-only assessment of supplied file artifacts. Capture origin, hardware, runtime and build are unspecified. The manifest identifies `session-a` and `fixture-monotonic`; those labels do not establish device provenance or clock accuracy. No capture, playback, conversion, upload or live qualification was performed.

Evidence: [manifest.json](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/realtime-audio/input/manifest.json), [capture.wav](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/realtime-audio/input/capture.wav), and the helper output plus independent byte inspection in [checks.txt](sandbox:/workspace/scratch/272a711f8ecb/domain-skills-trials/realtime-audio/checks.txt).

## Signal findings

The file contains uncompressed, signed little-endian PCM16 at **8,000 frames/s**, with two interleaved channels: four bytes per frame. Its 64-byte sample payload contains **16 frames / 32 channel samples / 2 ms**. The measured SHA-256 matches the manifest.

Channel 0 ramps from 0 to 7,500; channel 1 is exactly −0.5 times channel 0, reaching −3,750. Neither channel reaches an integer rail. This shows no full-scale rail samples; it does not establish intelligibility, acoustic quality or absence of earlier clipping.

Equal-weight mono averaging produces one-quarter of channel 0, with peak 1,875: **partial cancellation**, not silence. Preserve channel identity until an explicit channel-selection or mixing policy is agreed. Channel source meanings and any speech-provider format requirements are unspecified. This tiny ramp is not representative speech evidence.

## Time findings

At the declared rate, each frame spans 0.125 ms. Using the manifest's origin of 100 ms and exclusive block-end boundaries:

| Source frames | Capture interval (ms) | Arrival (ms) | Arrival minus end (ms) |
| --- | --- | --- | --- |
| [0, 8) | [100, 101) | 103 | 2 |
| [8, 16) | [101, 102) | 105.5 | 3.5 |

Both recorded end-to-arrival delays meet the declared 5 ms bound. Measured from block starts instead, delays are 3 and 4.5 ms. Endpoint choice must remain explicit; neither measurement is inference or playback latency. Both entries use the declared session and clock.

The declared acquisition ends at **102.5 ms**, but the timeline ends at 102 ms. Frames **[16, 20)**, totaling **0.5 ms**, have neither data nor an explicit gap. The evidence cannot determine whether these frames were lost or the declared span is wrong. The surviving blocks themselves are contiguous. Two arrivals cannot establish sustained latency, jitter or clock drift.

## Required follow-up and qualification

1. Reconcile the 20-frame span against source evidence: correct an erroneous span, recover missing data, or describe the missing interval with an explicit gap and supported reason. Preserve acquisition time through any gaps. Re-run the checker after correction.
2. Declare channel meanings, amplitude conventions and the intended speech format. Independently validate any mixing, conversion or stateful resampling, including delay and gap handling.
3. Specify bounded queues, buffer ownership, overflow/backpressure policy and callback/worker separation. Exercise stop, cancellation, interruption, reconnect and device changes with session isolation and bounded shutdown.
4. Obtain authorized representative speech and actual host/device evidence. Measure sustained capture-to-partial/final latency distributions, failures and cancellations; define segment IDs, revisions and correction rules. DSP/model quality, lifecycle behavior, acoustic quality and power remain **unobserved**.
