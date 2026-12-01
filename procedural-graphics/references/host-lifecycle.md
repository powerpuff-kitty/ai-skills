# Renderer host lifecycle

## Separate identities and ownership

Use distinct identities for recipe/schema, renderer/build, host protocol, session
and request revision. A late successful render from an old request must not replace
a newer composition. Copy or freeze accepted inputs before asynchronous dispatch.

Name the owner of the source recipe, worker, compiled module, runtime instance,
input/output allocation, image/texture, encoder, object URL and downloaded artifact.
A shared cache needs reference-aware disposal; task cleanup must not destroy another
consumer's resources. Never retain a view into mutable or growable Wasm memory after
ownership ends. Copy only when the receiving API requires it and include that copy
in resource accounting.

## Request state and recovery

Use bounded queues appropriate to the product. An interactive editor often needs one
active request and the newest pending snapshot; an export queue may need every
accepted job. Define what superseded, cancelled, timed-out and disposed callers
receive. Resolve/reject every accepted request exactly once.

Validate version, request identity and output shape before committing a response.
After cancellation, prevent late callbacks, decoders and encoders from committing
pixels or starting a download. Preserve the last accepted image when retry is useful.
Distinguish stopping computation from merely ignoring its result; describe the host's
actual cancellation support. Do not promise graceful cleanup after worker termination.

A failed module load should have an explicit retry path. Recreate poisoned/trapped
instances when required; do not retry an expensive failing recipe indefinitely.
Keep long-running work off an interactive main thread where the host permits it.
Never infer server-side preemption from browser worker behavior.

## Observe in the real host

Exercise rapid edits, slow module loading, stale success, stale error, cancellation
while encoding, teardown during rendering, explicit retry, and resource exhaustion.
Verify that controls remain operable and only the current accepted output is saved.
Record actual host/version and traces/screenshots that support the claim. A pure
state test does not establish worker lifetime, visible output or released GPU memory.

Use current primary runtime documentation for APIs and resource limits. The pinned
project pattern behind this guide is [Tintropy's host contract](https://github.com/powerpuff-kitty/tintropy/blob/bb247c50119ffa6e089f2094cae4c87046adc083/.agentic/docs/WASM_LIFECYCLE.md);
its historical thresholds and unexecuted deployment checks are not universal defaults.
