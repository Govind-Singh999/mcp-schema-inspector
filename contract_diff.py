"""Review MCP tool-contract changes without executing tools or calling APIs."""
import json
from pathlib import Path


def _index(manifest):
    if not isinstance(manifest, dict):
        raise ValueError('expected a tools array')
    if 'jsonrpc' in manifest or 'result' in manifest or 'error' in manifest:
        if (manifest.get('jsonrpc') != '2.0' or 'error' in manifest or
                'tools' in manifest or 'nextCursor' in manifest or
                type(manifest.get('id')) not in (str, int) or
                not isinstance(manifest.get('result'), dict)):
            raise ValueError('expected a successful JSON-RPC response')
        manifest = manifest['result']
    if manifest.get('nextCursor') is not None:
        raise ValueError('incomplete paginated snapshot; collect all pages first')
    if not isinstance(manifest.get('tools'), list):
        raise ValueError('expected a tools array')
    indexed = {}
    for tool in manifest['tools']:
        if not isinstance(tool, dict):
            raise ValueError('expected a tool object')
        name = tool.get('name')
        if not isinstance(name, str) or not name.strip() or name in indexed:
            raise ValueError('invalid or duplicate tool name')
        if not isinstance(tool.get('inputSchema'), dict):
            raise ValueError('expected inputSchema object')
        indexed[name] = tool
    return indexed


def compare(before, after):
    """Return deterministic review findings; not a compatibility or safety proof."""
    old, new = _index(before), _index(after)
    findings = []
    for name in sorted(old.keys() | new.keys()):
        if name not in old:
            findings.append({'tool': name, 'change': 'added'})
        elif name not in new:
            findings.append({'tool': name, 'change': 'removed'})
        else:
            for field in sorted((old[name].keys() | new[name].keys()) - {'name'}):
                if (field not in old[name] or field not in new[name] or
                        json.dumps(old[name][field], sort_keys=True, allow_nan=False) !=
                        json.dumps(new[name][field], sort_keys=True, allow_nan=False)):
                    findings.append({'tool': name, 'change': 'field_changed', 'field': field})
    return findings


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('--fail-on-change', action='store_true')
    args = parser.parse_args()
    try:
        changes = compare(*(json.loads(Path(p).read_text(encoding='utf-8'))
                            for p in (args.before, args.after)))
    except (ValueError, OSError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')
    print(json.dumps(changes, indent=2))
    return int(args.fail_on_change and bool(changes))


if __name__ == '__main__':
    raise SystemExit(main())
