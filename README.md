# MCP Schema Inspector

Compare two saved Model Context Protocol (MCP) tool lists before you update a client.
A tool can keep its name while a required input changes. This Python CLI shows
which top-level fields changed, even when the tools move between pages.

## Try the example

Use Python 3.10 or newer from the repository root. The examples run offline with
the standard library and synthetic JSON. No API key or MCP server is needed.

```sh
python compare_captures.py examples/before.json examples/after.json
```

In [the first capture](examples/before.json), `lookup` requires only `query`.
In [the second](examples/after.json), it also requires `collection`.
The `status` tool moved to the first page without changing its definition.

```json
[
  {
    "tool": "lookup",
    "change": "field_changed",
    "field": "inputSchema"
  }
]
```

A client that sends only `query` should review that new requirement.
The report points to the field. Inspect both schemas to decide how the change affects your client.

## Use the result in a test

```sh
python compare_captures.py examples/before.json examples/after.json --fail-on-change
```

This example intentionally exits with code **1**. Use the same file for both
arguments to see an empty report and exit code **0**.

| Exit code | Meaning |
| --- | --- |
| 0 | Comparison completed. With `--fail-on-change`, no differences were found. |
| 1 | The flag was set and the comparison found at least one difference. |
| 2 | Check the arguments, JSON, size limits or cursor sequence. |

## Choose an input

| What you have | Command |
| --- | --- |
| One flat manifest | `python app.py example.json` |
| Two complete, unpaginated results | `python contract_diff.py before.json after.json` |
| Two ordered arrays of captured pages | `python compare_captures.py examples/before.json examples/after.json` |

A captured page pairs a `requestCursor` with a `response`. Start with a null cursor.
Each following request uses the preceding response's `nextCursor`. The final
response has no continuation. The capture CLI accepts files up to 4 MiB each,
with up to 100 pages and 10,000 tools per capture.

## Scope and contributions

These utilities inspect saved data. They do not contact servers, run tools or
prove full JSON Schema compatibility. Reports can contain tool and field names.
Use fictional examples when sharing a bug report.

To contribute, fork this repository and add a small example or regression test.
Run `python -m unittest discover -v` and include the command, expected result and
observed result in your pull request.

## License

MIT. See [LICENSE](LICENSE).

## Project ownership

Govind Singh Kushwah — GOVIND AI LABS. Early-stage independent reference implementation with AI-assisted development.
