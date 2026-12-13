"""Compare two captured MCP tool-list page sequences in a CI-friendly command."""
import argparse
import json
import math
from pathlib import Path

from contract_diff import compare
from snapshot_pages import assemble_pages

MAX_BYTES = 4 * 1024 * 1024


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError("non-finite JSON number")


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("non-finite JSON number")
    return number


def read_capture(path):
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("capture exceeds input byte limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=reject_constant, parse_float=finite_float)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", help="JSON array of captured pages")
    parser.add_argument("after", help="JSON array of captured pages")
    parser.add_argument("--fail-on-change", action="store_true")
    args = parser.parse_args(argv)
    try:
        before = assemble_pages(read_capture(args.before))
        after = assemble_pages(read_capture(args.after))
        changes = compare(before, after)
    except (OSError, ValueError, RecursionError):
        # Do not echo input, private paths, or schema values in error logs.
        parser.exit(2, "Invalid or incomplete capture; check JSON, cursor chain and size limits.\n")
    print(json.dumps(changes, ensure_ascii=True, indent=2))
    return int(args.fail_on_change and bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
