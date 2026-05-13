# CLI Payload Input and Output Completeness

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Complete the Codec CLI adapter so it can exercise the NC-SI Codec through all agreed command-line input and output modes. This slice should make CLI input unambiguous for direct hex, file bytes, file hex text, stdin bytes, and stdin hex text, and ensure both Human-readable Decode Output and JSON Decode Output remain complete enough to expose the API's decode effects.

## Acceptance criteria

- [ ] CLI decode accepts direct hex input.
- [ ] CLI decode accepts file input as raw bytes when requested.
- [ ] CLI decode accepts file input as hex text when requested.
- [ ] CLI decode accepts stdin input as raw bytes when requested.
- [ ] CLI decode accepts stdin input as hex text when requested.
- [ ] Input format selection clearly distinguishes raw bytes from hex text for files and stdin.
- [ ] Hex input accepts common separators and prefixes while output stays normalized.
- [ ] CLI encode output defaults to lowercase continuous hex.
- [ ] CLI encode supports pretty hex output.
- [ ] Human-readable Decode Output is complete rather than lossy, including decoded fields, raw wire values, checksum status, raw bodies, trailing bytes, and diagnostics when present.
- [ ] JSON Decode Output uses stable field names and lowercase continuous hex strings for all bytes.
- [ ] CLI success writes to stdout, errors write to stderr, argument errors exit with argparse semantics, and protocol errors exit non-zero as agreed.
- [ ] Tests cover all input modes, output normalization, JSON structure, human output completeness, stdout/stderr behavior, exit codes, and representative CLI/API equivalence.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
- .scratch/ncsi-codec/issues/03-raw-body-and-unknown-payload-support.md
