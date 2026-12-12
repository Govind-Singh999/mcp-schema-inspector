# GSM-C01 — MCP contract regression

## Usage

Compare two synthetic or authorized MCP tool manifest exports (JSON object containing a `tools` array):

```sh
python contract_diff.py before.json after.json --fail-on-change
python -m unittest discover -v
```

Exit 0 for successful comparison without a gated change, 1 for a change with the flag, 2 for handled invalid input. Findings list tool additions, removals and changed top-level tool fields without echoing field values. Object-key ordering is ignored; array ordering is conservatively treated as meaningful. This is a review aid, not semantic JSON Schema compatibility analysis, a security guarantee, or a live MCP connection. Tool names are included in reports; use synthetic inputs for public examples.

## Reproducible evidence

- Base main: 0b47ccde5e610a33a1a46c5ef4e598c0b8540eeb.
- Existing PR #1 remains independent; no edits to app.py, test_app.py or MIT LICENSE.
- Eight new unittest methods passed in temporary isolated test environment; CLI change gate returned exit 1.
- Tested source blob b48c013a2a7b66a5c88a0a0c9b21991b2dcfd2c1; test blob 6393348c79b1c996dde6982b88c97aece3aeb9ce. Both verified by GitHub readback.
- CI and independent review pending; no merge or release asserted.

## Sponsorship roadmap status

- GSM01: initial research: https://github.blog/open-source/accelerate-developer-productivity-with-these-9-open-source-ai-and-mcp-projects/ and https://github.com/microsoft/foss-fund. Existing security scanners already compete in this area; no novelty or funding claim.
- GSM02: public sponsorship status not independently verified; do not add funding configuration until verified.
- GSM03: this repository's MIT license, main, source and existing PR inspected; remaining portfolio audit pending.
- GSM04: contract regression prototype and tests on review branch.
- GSM05: live integrations not implemented; validate real exports and schema variations next.
- GSM06: usage and limitations documented; community adoption unverified.
- GSM07: Microsoft FOSS Fund is a researched lead, not a confirmed sponsor or application.
- GSM08: checkpoint recorded; verify CI/review then advance eligible tasks. No paid services, outreach, financial actions or third-party code copied.
