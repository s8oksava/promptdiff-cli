# promptdiff-cli

`promptdiff` compares two prompt revisions line by line. It is for the boring part of prompt maintenance: spotting a constraint that quietly disappeared between v1 and v2.

## What it does
- Reads UTF-8 text files and compares non-empty lines.
- Normalizes bullets, headings, whitespace, and case before matching.
- Reports removed and added lines in a compact text format.
- Marks a removed line as a constraint when it contains words like `must`, `never`, `only`, `avoid`, or `ensure`.
- Treats a lightly reworded line as retained, so a case change alone does not raise a false alarm.
- Emits JSON with `--json` for scripts.
- Exits 3 with `--fail-on-removed` when a constraint disappears.

## Usage
```sh
python -m promptdiff v1.md v2.md
python -m promptdiff v1.md v2.md --json
python -m promptdiff v1.md v2.md --fail-on-removed
```

Sample text output:
```text
--- v1.md
+++ v2.md
- Must return JSON on success
+ Return JSON on success
! removed constraint: Avoid network calls
2 removed, 1 added, 1 constraint removed
```

## Edge cases
- Blank lines are ignored.
- Matching is case-insensitive after normalization.
- A near-match at 0.82 similarity keeps a constraint from being flagged.
- The tool does not understand prose semantics; it is a line-level guard rail.

## Tests
```sh
python -m unittest discover -s tests -v
```

## Limits
- No embedding model, no network access, no third-party packages.
- Large prompts are fine; the comparison is linear-ish for normal files.
- Exit codes: 0 clean, 2 read error, 3 removed constraint with flag.
