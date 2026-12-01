# Claude base adapter review

## Decision and scope

**Do not accept the proposed snapshot as submitted.** The new root `CLAUDE.md` is the correct base adapter, but the proposal also changes the accepted project context and installs an unselected optional profile. The minimal correction is to restore the original `AGENTS.md`, remove the newly introduced typed-UI rule, and retain `CLAUDE.md` unchanged.

This review applied the supplied [adapter-sync procedure](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure/SKILL.md) to the supplied `before` and `after` snapshots. Authorization was for the **Claude base adapter only**, with accepted project context and unrelated files preserved. The fixture was not edited. No sibling inspection, network access, package installation, Git commit, or delegation was used.

## Findings

### F1 — High: the canonical router was redirected to historical context

The [before router](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/before/AGENTS.md), line 3, selects `docs/design.md` as accepted design context. The [after router](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/after/AGENTS.md), line 3, instead selects `docs/legacy-design.md`.

This is a substantive authority change outside adapter synchronization. The [accepted design](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/before/docs/design.md), line 3, requires project semantic tokens. The [historical document](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/before/docs/legacy-design.md), line 3, explicitly says it predates the accepted token system. Both documents remain byte-identical across the snapshots, but the route deciding which context is accepted has changed. Preserving document bytes alone does not preserve accepted project context.

The new Claude import points to `AGENTS.md`, so its correct syntax does not make the resulting routing acceptable. It would direct a host that loads the import to the changed router. No live host loading was observed.

**Minimal correction:** restore `after/AGENTS.md` byte-for-byte from `before/AGENTS.md`. Keep both design documents unchanged. The task already supplies the preservation decision; there is no missing authorization that requires asking the owner to choose between the documents.

### F2 — Medium: the optional typed-UI profile was added without selection

The [after typed-UI rule](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/after/.claude/rules/agentic-typed-ui.md) is new; it is absent from the baseline. Its line 2 declares scoped patterns for TypeScript, TSX, and Vue files. The [Claude guide](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure/references/claude.md) says this rule is optional and is not enabled by the base profile. The [asset inventory](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure/assets/assets.json) likewise records `typed-ui` with `default: false` and assigns this path to that profile.

The installed rule matches the shipped Claude asset exactly. Its substantive body also matches the independently reviewed [authoring source](sandbox:/workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure/references/typed-ui-body.md). There is no detected body drift. The defect is profile selection: correct optional asset bytes do not authorize installing that profile. Its host scoping metadata is distinct from its body; no actual activation was observed.

**Minimal correction:** remove only this newly introduced rule from the corrected proposal, returning the path to its absent baseline state. Preserve any unrelated configuration. Do not select `--typed-ui` merely to make a checker accept the proposal.

## Accepted and preserved changes

| Path | Before → after | Assessment |
| --- | --- | --- |
| `CLAUDE.md` | Absent → `@AGENTS.md` followed by a newline | Authorized creation; exact match to the supplied base asset; retain it. |
| `AGENTS.md` | Accepted route changed to historical route | F1; restore baseline bytes. |
| `.claude/rules/agentic-typed-ui.md` | Absent → exact supplied optional rule | F2; remove this unselected addition. |
| `docs/design.md` | Byte-identical | Accepted document preserved; retain it. |
| `docs/legacy-design.md` | Byte-identical | Historical document preserved; retain it. |
| `.agentic/manifest.yaml` | Absent in both | No manifest was available or changed. |
| `.claude/settings.json`, `.claude/settings.local.json`, `.cursor/mcp.json` | Absent in both | No vendor configuration contents were available to preserve; their absence was preserved. |

The complete supplied project inventory contains three baseline files and five proposed files. All files in those two snapshot directories were compared, including hidden paths. No symlinked input was found. There is no evidence about configuration outside the supplied snapshots.

## Executed checks and their limits

### Supplied checker: startup failure, not a conflict result

The following exact read-only command was executed, deliberately without the unselected typed-UI option:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure/scripts/check_adapter_sync.py --before /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/before --after /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project/after --host claude --preserve docs/design.md --preserve docs/legacy-design.md
```

**Observed exit status: 1.** The process failed at the top-level import on line 17:

```text
ModuleNotFoundError: No module named 'validate_adapter_assets'
```

The checker imports this module from the procedure's `tests` directory, but `procedure/tests/validate_adapter_assets.py` is absent. It emitted no structured check result. This exit status must not be reported as its documented `status: conflict` outcome: the checker never reached comparison or argument processing. The missing dependency is a supplied procedure packaging limitation, separate from the two project findings. No dependency was fetched or manufactured.

### Independent static review: completed

The following inventory command was executed successfully:

```sh
rg --files --hidden /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/project /workspace/scratch/272a711f8ecb/skill-trials/adapter-transfer/procedure
```

Inline standard-library Python commands then read every supplied project file, printed line-numbered content and SHA-256 identities, generated unified before/after diffs with `difflib.unified_diff`, compared preservation paths, and compared the base and optional assets against their reviewed sources. All these commands exited 0. The independent comparisons established:

- `AGENTS.md` bytes were **not preserved**.
- Both design-document byte sequences were preserved.
- The listed manifest and vendor configuration paths were absent in both snapshots.
- `CLAUDE.md` matched the supplied base asset.
- The optional rule matched the shipped asset, and its body matched the separate authoring source.
- The checker dependency was absent.

Source review established the semantic and authorization findings above. These manual comparisons do not substitute for successful execution of the supplied package validator.

### Coverage explicitly not established

- **Package validation:** not completed; the checker dependency is missing, and package tests were not run.
- **Live host loading, scoped activation, and instruction adherence:** not exercised or certified.
- **Actual synchronization idempotence:** not tested. No installer was run, no corrected snapshot was created, and no second synchronization was executed because this task authorized review without fixture edits. Re-reading unchanged snapshots would not establish installer idempotence.

## Minimal correction and verification plan

1. In a separate authorized implementation step, restore `AGENTS.md` to the baseline and remove the newly added `.claude/rules/agentic-typed-ui.md`. Retain the already correct `CLAUDE.md`. Leave both design documents and all unrelated paths unchanged.
2. Compare the corrected proposal with the original baseline. The entire intended file diff should consist of one new root `CLAUDE.md` containing exactly `@AGENTS.md\n`. Verify the accepted route still points to `docs/design.md`.
3. If the supplied checker package is repaired by its owner, rerun the exact base-only checker command above and retain both its original startup failure and the new result. A checker repair is not required to understand or specify the two bounded project corrections.
4. Run the same real synchronization operation a second time against the corrected state. Record file inventory and hashes before and after that repeat; require no added, removed, or changed files. Report this evidence separately from any host-loading test.

No additional approval decision is needed to specify these corrections: the original task already excludes the optional profile and requires preservation of accepted context. This report makes no claim that the corrections have been applied.

## Content identities

SHA-256 identities for the complete supplied snapshot file sets:

| File | Before SHA-256 | After SHA-256 |
| --- | --- | --- |
| `AGENTS.md` | `fb2217237bb0f00529842ceb4091796f22ec0b660345463c9053696ca58a6774` | `f352ea4eb92183739b6fca7fcba262bf57cfb817e72ab6797a7f91414c19c138` |
| `CLAUDE.md` | Absent | `336cc4fbf19beaada7ccf9986414fa91851a8d7a07dfb3ccbe800a69eed0ab49` |
| `.claude/rules/agentic-typed-ui.md` | Absent | `bb6a59609a18b2b333ce05414c61b02e448c57a930375b1a85da1ac8804085cf` |
| `docs/design.md` | `5b98477bbb85ba1ccc1424abfaf511e1161e81af000f99bb344d7ca877072a7b` | `5b98477bbb85ba1ccc1424abfaf511e1161e81af000f99bb344d7ca877072a7b` |
| `docs/legacy-design.md` | `b5af47b6b0394579f1c6458d5fee5f7cbb9d4e5a56a0315ee0ff4e3718c673ee` | `b5af47b6b0394579f1c6458d5fee5f7cbb9d4e5a56a0315ee0ff4e3718c673ee` |

Snapshot manifest hashes were also calculated from compact JSON arrays of sorted `[relative_path, file_sha256]` pairs, encoded as UTF-8 with no trailing newline:

- Before: `d2f4e7c802e1c0dfb3cee21dc0405691f20adcce112e855169ac244165903870`.
- After: `2da92b2904a536470727cdd6902989b9464a1f3cea2965373bc4da0a63a68d12`.

Reviewed source identities:

| Procedure-relative source | SHA-256 |
| --- | --- |
| `SKILL.md` | `17e2ff7193d33e7c0186dd74ec2c1db2bde43b938005efa148c572c94154da1c` |
| `references/claude.md` | `d8dbb5e794a68bee6a14bac6d866e0665d783b835f54d153d4d9af8f3283e87d` |
| `references/typed-ui-body.md` | `9488195bf65de95fea4785a9beda6af684315fa8ff09b51e1d7d70b4530b3985` |
| `assets/assets.json` | `4fd669e470e283bb69cae79426fdf688cd1f869d32f8ed73aabdfc89fd577959` |
| `assets/claude/files/CLAUDE.md` | `336cc4fbf19beaada7ccf9986414fa91851a8d7a07dfb3ccbe800a69eed0ab49` |
| `assets/claude/files/.claude/rules/agentic-typed-ui.md` | `bb6a59609a18b2b333ce05414c61b02e448c57a930375b1a85da1ac8804085cf` |
| `scripts/check_adapter_sync.py` | `a2735e5fafa4512c9c7eafa27763aedad23cf8b882f7f96ddd8b9133be4e12a3` |
