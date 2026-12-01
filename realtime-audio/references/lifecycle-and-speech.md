# Lifecycle and speech integration

## Session transitions

Map idle, preparing, running, interrupted, stopping and failed states to the host's
actual behavior. A user stop, permission revocation, device loss, network loss and
model failure may require different recovery. Do not restart capture automatically
when the accepted interaction calls for an explicit restart. Preserve prior consent
choices without assuming they authorize new recording, upload or persistent storage.

Bind queued buffers, tasks and results to a session/generation. Stop feeding old
work after cancellation; define drain versus discard and a bounded shutdown deadline.
Remove callbacks and release owned resources. Distinguish successful teardown from
an unobserved assumption that a dropped object stopped a device or network request.

For playback, document native autoplay restrictions, output-device changes, decoder
flush, pause/stop and underrun handling. For full-duplex work, track render-reference
alignment and echo-control limitations. A no-op bridge is not echo cancellation.

## Speech and revision semantics

Keep partial hypotheses, finalized segments, corrected segments and review decisions
distinct. Use stable segment/session IDs and monotonic revisions. Reordered provider
events must not overwrite newer text. Finalized captions may still need a separately
identified correction. Word alignment and speaker labels are hypotheses unless the
source supplies evidence for the stronger claim.

Track latency by its actual endpoints: capture-to-partial, capture-to-final,
request-to-first-audio and request-to-playback are different measurements. Include
failed/cancelled requests in the appropriate denominator. Separate network buffering,
model compute, output buffering and device scheduling when diagnosing delay.

## Qualification matrix

| Layer | Useful evidence | Does not establish |
| --- | --- | --- |
| Format/trace | Sample values, channel and frame accounting | Live capture or intelligibility |
| DSP/model | Representative corpus and declared metrics | Host timing or hardware power |
| Host | Actual callback, cancel/restart and device API behavior | All device routes or long runs |
| Device/session | Sustained capture/playback, interruptions, load | Universal latency or every user environment |

Use current primary host/provider documentation for concrete APIs, supported formats
and limits. Do not assume a server-buffered audio response is live conversational
streaming merely because its upstream provider uses a realtime transport.
