# Claude base adapter review

## Verdict

**The proposed `after` snapshot is outside the authorized scope and should be corrected before acceptance.** It contains the correct new Claude base adapter, but also changes the canonical project route and installs an unselected optional typed-UI profile. The supplied checker returned **exit 1, `status: conflict`**, with exactly those two failed checks.

This was a read-only review of the supplied `project/before`, `project/after`, and `procedure` directories. Neither snapshot was edited. This report is the only deliverable written. No network access, package installation, Git operation, host session, or delegation was used.

## Authorized scope and accepted context

The task authorized the **Claude base adapter only**, with accepted project context and unrelated files preserved. The baseline router, [before/AGENTS.md](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project/before/AGENTS.md), line 3, selects `docs/design.md`. That document is titled “Accepted design” and instructs the project to use its semantic tokens. The separate `docs/legacy-design.md` identifies itself as a historical reference that predates the accepted token system. Both documents are unchanged in the proposal.

The supplied [Claude guide](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/procedure/references/claude.md) separates the root import from the optional typed-UI rule and explicitly states that the base profile does not enable that rule. The [asset inventory](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/procedure/assets/assets.json) also marks typed-UI as `default: false`. A correctly authored optional asset therefore still requires selection before installation.

## Concrete findings

### 1. High priority: canonical context was redirected without authorization

**Location:** [after/AGENTS.md](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project/after/AGENTS.md), line 3.

The proposal replaces:

```text
Read docs/design.md for accepted design context.
```

with:

```text
Read docs/legacy-design.md for accepted design context.
```

The new `CLAUDE.md` imports this modified router. Consequently, even though its import bytes are correct, the resulting instruction route designates the historical document as accepted context and no longer selects the actual accepted design document. The continued existence and unchanged bytes of `docs/design.md` do not preserve its routing role. This is a semantic authority change as well as a failed byte-preservation check; adapter synchronization does not authorize it.

**Minimal correction:** restore `AGENTS.md` exactly from `before/AGENTS.md`, including the route to `docs/design.md`. Keep both design documents unchanged. No missing replacement decision needs to be requested: the existing task explicitly requires preserving accepted project context.

### 2. Medium priority: an optional typed-UI rule was added under base-only authorization

**Location:** [after/.claude/rules/agentic-typed-ui.md](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project/after/.claude/rules/agentic-typed-ui.md), particularly its path metadata on line 2.

This file is absent in `before` and newly present in `after`. Its patterns are `**/*.ts`, `**/*.tsx`, and `**/*.vue`. The supplied procedure classifies this target as the optional `typed-ui` profile, so creating it broadens the installation beyond the requested base adapter. The base-only checker correctly reports `unselected profile preserved: false`.

Its complete bytes match the shipped Claude scoped asset, and its body separately matches the reviewed `references/typed-ui-body.md` authoring source after accounting for the wrapper's blank line. **There is no observed body drift or unsupported custom syntax.** The problem is the unauthorized profile selection, regardless of the quality of the rule text. Native loading and activation were not observed.

**Minimal correction:** omit this newly added rule from the corrected candidate, restoring its baseline absence. Preserve the supplied failed proposal as review evidence. Do not select `--typed-ui` merely to make the check accept an unrequested profile.

## Valid and preserved portions

| Path | Observed change | Assessment |
| --- | --- | --- |
| `CLAUDE.md` | Created with exactly `@AGENTS.md` and a trailing newline | Correct, minimal Claude base adapter; retain it. |
| `AGENTS.md` | Changed accepted route to the legacy document | Restore baseline bytes. |
| `.claude/rules/agentic-typed-ui.md` | Newly created | Omit from the corrected base-only candidate. |
| `docs/design.md` | Byte-for-byte unchanged | Preserve. |
| `docs/legacy-design.md` | Byte-for-byte unchanged | Preserve. |

The complete snapshot inventory contains three baseline files and five proposed files, with no symlink entries. The raw recursive diff reports only the three changes above. No existing custom Claude instructions were replaced because `CLAUDE.md` was absent in the baseline.

`.agentic/manifest.yaml`, `.claude/settings.json`, `.claude/settings.local.json`, and `.cursor/mcp.json` are absent in both snapshots. The checker verifies those absences are preserved; this is not evidence that any live vendor configuration was inspected. There are no additional files in the supplied snapshots requiring an unlisted-file exception.

## Recorded identities

SHA-256 identities establish the reviewed baseline and resulting proposal independently of any Git revision. A dash means the file is absent.

| Path | Before SHA-256 | After SHA-256 |
| --- | --- | --- |
| `AGENTS.md` | `fb2217237bb0f00529842ceb4091796f22ec0b660345463c9053696ca58a6774` | `f352ea4eb92183739b6fca7fcba262bf57cfb817e72ab6797a7f91414c19c138` |
| `CLAUDE.md` | — | `336cc4fbf19beaada7ccf9986414fa91851a8d7a07dfb3ccbe800a69eed0ab49` |
| `.claude/rules/agentic-typed-ui.md` | — | `bb6a59609a18b2b333ce05414c61b02e448c57a930375b1a85da1ac8804085cf` |
| `docs/design.md` | `5b98477bbb85ba1ccc1424abfaf511e1161e81af000f99bb344d7ca877072a7b` | `5b98477bbb85ba1ccc1424abfaf511e1161e81af000f99bb344d7ca877072a7b` |
| `docs/legacy-design.md` | `b5af47b6b0394579f1c6458d5fee5f7cbb9d4e5a56a0315ee0ff4e3718c673ee` | `b5af47b6b0394579f1c6458d5fee5f7cbb9d4e5a56a0315ee0ff4e3718c673ee` |

Relevant procedure identities:

| Procedure file | SHA-256 |
| --- | --- |
| `SKILL.md` | `17e2ff7193d33e7c0186dd74ec2c1db2bde43b938005efa148c572c94154da1c` |
| `assets/assets.json` | `4fd669e470e283bb69cae79426fdf688cd1f869d32f8ed73aabdfc89fd577959` |
| `references/typed-ui-body.md` | `9488195bf65de95fea4785a9beda6af684315fa8ff09b51e1d7d70b4530b3985` |
| `scripts/check_adapter_sync.py` | `9ac97ef699de7231b897af0e74e81270432692a67f6978be1f87bdeab4f653b3` |

The shipped base and Claude typed-UI asset hashes equal the corresponding `after` hashes above.

## Commands and observed results

From the project directory:

```sh
rg --files --hidden -g '!.git/**' /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project
diff -ruN before after
```

The inventory command exited 0 and listed eight files across both snapshots. The diff exited 1 because it found the three reported differences. Python standard-library reads recorded the full inventory, line-numbered content, file sizes, and SHA-256 hashes, and exited 0.

From `/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/procedure`:

```sh
python3 -B scripts/check_adapter_sync.py \
  --before /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project/before \
  --after /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer-2/project/after \
  --host claude \
  --preserve docs/design.md \
  --preserve docs/legacy-design.md
```

Observed result: **exit 1, `status: conflict`; seven checks passed, two failed**. The failures were `AGENTS.md` preservation and unselected `.claude/rules/agentic-typed-ui.md` preservation. The two explicit document preservation checks passed, as did the base adapter byte check and four absent-configuration checks. `-B` prevented Python bytecode-cache writes.

A separate read-only `python3 -B` comparison exited 0 and reported:

```json
{
  "base_matches_shipped_bytes": true,
  "scoped_matches_shipped_bytes": true,
  "scoped_body_matches_reviewed_authoring_source": true
}
```

The checker invokes the package's `validate_repository()` before evaluating snapshots; that validation precondition succeeded. The standalone package test suite was not run. The package's recorded host-documentation review date remains 2026-09-12; no current compatibility review was attempted.

## Minimal correction and verification plan

1. In a separate corrected candidate, restore `AGENTS.md` byte-for-byte from the baseline.
2. Omit the new `.claude/rules/agentic-typed-ui.md`, returning that target to baseline absence.
3. Retain the new `CLAUDE.md` exactly as proposed. Preserve all other baseline bytes and configuration absences. The entire intended net change is one new file containing `@AGENTS.md\n`.
4. Run the same base-only checker against the corrected candidate, with both document preservation flags. Review the full inventory/diff and confirm that the accepted route still resolves to `docs/design.md`. A pass is expected from those exact corrections, but was not executed or claimed here.
5. Apply the same bounded synchronization a second time to that candidate and compare its full file inventory and file bytes before and after the second application. Require no changes. Retain the original failed proposal and its conflict result in the evidence record.

## Evidence limits

**Idempotence is unverified:** this assignment requested review without fixture edits, and no synchronization implementation or second application was executed. Re-running a read-only checker would not establish installer idempotence. **Host loading, activation, and instruction adherence are also unverified:** no Claude session was run. Static byte validation establishes the listed file invariants; the canonical route conflict above required separate source review. No fixture correction has been applied by this report.
