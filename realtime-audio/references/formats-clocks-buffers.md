# Formats, clocks and buffers

## Signal contracts

A frame contains one sample per channel. Declare sample type, width, endianness,
interleaving, channel order, rate, amplitude convention and valid ranges. Validate
non-finite host input before writes when that is the accepted contract. Keep source
channels until the intended mix/downmix; averaging channels can cancel phase-inverted
signals and must not be an invisible preprocessing choice.

Reframing changes block boundaries; resampling changes the sample clock. Preserve
resampler state across blocks, account for filter delay, and test chunked versus batch
behavior including flush, discontinuity and end-of-stream. Clipping counters/sample
peaks do not establish perceptual quality, true-peak compliance or speech intelligibility.

## Time and gaps

Use source frame position plus an explicit session clock to describe acquisition.
Keep arrival, inference completion and playback time separate. A network reconnect or
clock reset starts a new epoch or records a discontinuity. Dropped samples create a
known gap; joining retained WAV samples does not erase the acquisition gap.

Compare two clocks only with an observed mapping, drift and uncertainty. Distinguish
same-source latency from cross-source overlap. A low reported latency from mismatched
wall and monotonic clocks is not valid evidence. Choose timestamp origin, rounding and
which endpoint a block time represents before calculating latency.

## Bounded execution

For each boundary record capacity, overflow policy, backpressure, underrun response
and ownership. Choose drop-oldest/drop-newest/blocking according to accepted behavior;
blocking a real-time callback is not an interchangeable option. Keep network, disk,
model loading and expensive inference outside timing-critical callbacks. Allocation,
locks and callback deadlines require actual instrumentation under representative load.

Use a deterministic signal for format/DSP correctness and authorized representative
recordings for acoustic quality. Device qualification needs real capture/playback,
route changes, interruptions, sustained load and intended hardware. Avoid retaining
raw recordings when aggregate diagnostics establish the needed claim.

## PCM/timeline helper

```sh
python3 scripts/check_pcm_timeline.py tests/fixtures/manifest.json
python3 -I -m unittest discover -s tests -p test_evidence.py -v
```

Manifest v1 binds an actual classic RIFF/WAVE PCM16 hash to a single-clock
acquisition record. The helper validates 16-bit precision, format/block alignment,
byte rate, complete chunk lengths and frame divisibility before decoding samples.
Compressed, extensible, other-precision and empty-audio inputs are unsupported;
their non-pass outcome is distinct from a measured silent signal. Unknown RIFF
chunks can be skipped only within their validated declared bounds.
The contract declares rate/channels, session/clock IDs, origin in milliseconds,
captured frame span and an arrival-latency bound. Blocks are contiguous source-frame
intervals, either `data` with arrival time or `gap` with a reason. Data blocks account
for all WAV frames; gaps advance acquisition time without consuming WAV samples.

The helper checks format, complete sample payload, frame reconciliation, explicit gaps,
session identity and recorded latency. Sample-peak integers and rail-sample counts
are descriptive diagnostics, not acoustic scores. The tiny bundled recording is
synthetic stereo data with one explicit gap; it contains no captured speech.

Python standard library only. Inputs are capped at 1 MiB JSON/16 MiB WAV; timestamps
and numeric inputs must be finite and bounded, with booleans rejected. Exit 0 means
recorded checks pass, 1 means invalid/inconsistent evidence, and 2 means unavailable
files, unsupported WAV/version, symlink paths or unresolved cross-clock mapping.
It does not run capture, processing, playback, resampling, ASR or an audio callback.
