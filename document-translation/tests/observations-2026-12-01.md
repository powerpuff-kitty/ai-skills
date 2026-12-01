# Observations — 2026-12-01

## Executed scope

`python3 -I -m unittest discover -s tests -p 'test_*.py' -v`
ran from a byte-identical complete `document-translation` folder copy with no sibling skills using Python 3.12.14: **12 passed, 0 failed**.
The [case record](cases.json) retains helper, test and fixture identities.

The tests exercise the supplied synthetic data and relevant deliberately broken
variants. They also invoke the real command-line helper and check unavailable
input behavior. They make no network/provider call and write only disposable
test copies. No source project application was run.

## Evidence boundary

A pass establishes only the documented helper's artifact relationships and checks.
The task scenarios remain `not_run`; these are not fresh-agent outcomes or native
host registration/selection evidence. Recorded synthetic review metadata does not
represent a real person's linguistic approval. Supplied model fixtures are not
provider captures or resource measurements. Actual browser/native rendering,
linguistic quality, extraction fidelity and live model behavior require their own
relevant task evidence.

## Post-review malformed-input regression — 2026-12-01

After explicit string validation was added before enum membership for source segment kind,
`python3 -I -m unittest discover -s tests -p 'test_*.py' -v`
ran from the repository's `document-translation` directory using Python 3.12.14:
**14 passed, 0 failed**. This run applies to the hashes below; the earlier
standalone-copy observation and its identities remain historical.

New subprocess cases supply arrays, objects, booleans, nulls, numbers and unsupported
strings at the affected enum fields. They require parseable JSON stdout,
`status: unavailable`, exit code 2 and no traceback. An excessive nesting case
exercises the same CLI boundary; this runtime accepted 2,000 array levels, so the
initial depth-specific assertion was corrected to the observed 10,000-level
parser failure before the passing run. Existing valid/conflicting evidence checks
continue to pass. The original reviewer-supplied array reproduction was also run
without modification: it returned unavailable JSON, exit 2 and empty stderr.

| Verified file | SHA-256 |
| --- | --- |
| `scripts/check_alignment.py` | `951a4aefd7cdb870f4fa071bc6b1e07180c0c10b176955aabdebe979a2696890` |
| `tests/test_alignment.py` | `68e19b5fb11350a862e7eadcf946387b7235e617141ea218f888bdf2fbe5ffb1` |

The [case record](cases.json) retains current fixture identities and the prior
helper observation. This is helper error-handling evidence only; it adds no
fresh-agent, linguistic, extraction, browser, provider-call or model-quality claim.
