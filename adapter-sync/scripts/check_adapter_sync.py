#!/usr/bin/env python3
"""Read-only byte checks for a before/after copy of selected shipped adapters.

This does not parse arbitrary host instructions or prove semantic consistency.
Exit 0: scoped invariants pass; 1: change/conflict detected; 2: unavailable input.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import sys

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / 'tests'))
try:
    from validate_adapter_assets import FILES, load_bundle, validate_repository
except ImportError:
    print(json.dumps({
        'status': 'unavailable',
        'reason': 'required local validator is unavailable; retain the complete skill folder including tests/validate_adapter_assets.py',
    }))
    raise SystemExit(2)

PRESERVE = ('AGENTS.md', '.agentic/manifest.yaml', '.claude/settings.json',
            '.claude/settings.local.json', '.cursor/mcp.json')


def read_file(root: Path, relative: str) -> bytes | None:
    path = PurePosixPath(relative)
    if path.is_absolute() or not path.parts or '..' in path.parts or '\\' in relative:
        raise ValueError('preserved paths must be relative files inside each snapshot')
    target = root
    for part in path.parts:
        target = target / part
        if target.is_symlink():
            raise ValueError(f'linked input is not supported: {relative}')
    return target.read_bytes() if target.exists() else None


def digest(value: bytes | None) -> str | None:
    return hashlib.sha256(value).hexdigest() if value is not None else None


def compare(before: Path, after: Path, hosts: list[str], typed_ui: bool = False,
            preserve: list[str] | None = None) -> dict:
    for root in (before, after):
        absolute = root.absolute()
        if any(part.is_symlink() for part in (absolute, *absolute.parents)):
            raise ValueError('linked snapshot roots or ancestors are not supported')
    if not before.is_dir() or not after.is_dir():
        raise ValueError('both snapshots must be existing directories')
    if not hosts or any(host not in FILES for host in hosts):
        raise ValueError('select claude, cursor or codex')
    if read_file(before, 'AGENTS.md') is None or read_file(after, 'AGENTS.md') is None:
        raise ValueError('canonical AGENTS.md is required in both snapshots')
    bundle_errors = validate_repository()
    if bundle_errors:
        raise ValueError('shipped assets failed validation')
    _, assets = load_bundle()
    rows = []
    for name in sorted(set(PRESERVE) | set(preserve or [])):
        old, new = read_file(before, name), read_file(after, name)
        rows.append({'path': name, 'check': 'preserved', 'pass': old == new,
                     'before_sha256': digest(old), 'after_sha256': digest(new)})
    for host in sorted(set(hosts)):
        for source, target, profile in FILES[host]:
            if profile == 'typed-ui' and not typed_ui:
                # Opting into base synchronization does not authorize changing this file.
                old, new = read_file(before, target), read_file(after, target)
                passed, reason = old == new, 'unselected profile preserved'
            else:
                old, new = read_file(before, target), read_file(after, target)
                expected = assets[source].encode('utf-8')
                if target == 'CLAUDE.md' and old not in (None, expected):
                    # Preserve a custom file byte-for-byte; accept only appending the import.
                    # Existing import syntax/placement requires manual review, not a heuristic parser.
                    simple = not any(token in old for token in (b'```', b'~~~', b'<!--'))
                    terminal_import = old.splitlines()[-1:] == [b'@AGENTS.md']
                    if simple and terminal_import and old.count(b'@AGENTS.md') == 1:
                        passed, reason = new == old, 'custom bytes and existing terminal import preserved'
                    elif not simple or b'@AGENTS.md' in old:
                        passed, reason = False, 'custom import or markup requires manual review'
                    else:
                        appended = old + (b'' if not old or old.endswith(b'\n') else b'\n') + expected
                        passed, reason = new == appended, 'custom bytes preserved; import appended'
                elif old not in (None, expected):
                    passed, reason = False, 'divergent existing rule requires ownership review'
                else:
                    passed, reason = new == expected, 'matches reviewed shipped adapter'
            rows.append({'path': target, 'check': reason, 'pass': passed,
                         'before_sha256': digest(old), 'after_sha256': digest(new)})
    return {'status': 'pass' if all(row['pass'] for row in rows) else 'conflict',
            'checks': rows, 'coverage': 'selected shipped adapters and listed preserved files only',
            'unverified': ['semantic instruction conflicts', 'unlisted files',
                           'host loading, activation and adherence']}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', required=True, type=Path)
    parser.add_argument('--after', required=True, type=Path)
    parser.add_argument('--host', action='append', required=True, choices=sorted(FILES))
    parser.add_argument('--typed-ui', action='store_true')
    parser.add_argument('--preserve', action='append', default=[], metavar='RELATIVE_FILE')
    args = parser.parse_args()
    try:
        result = compare(args.before, args.after, args.host, args.typed_ui, args.preserve)
    except ValueError as exc:
        print(json.dumps({'status': 'unavailable', 'reason': str(exc)}))
        return 2
    except (OSError, UnicodeError):
        # Do not expose file contents, absolute paths or underlying IO diagnostics.
        print(json.dumps({'status': 'unavailable', 'reason': 'invalid, unreadable or unsupported input'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
