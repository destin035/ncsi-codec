# Pass-through Statistics

Status: ready-for-agent
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 `Get NC-SI Pass-through Statistics` Control Command and matching Control Response. Use DSP0222 1.2.0 as the source of truth for response field order and payload length.

## Acceptance criteria

- [ ] Python models exist for `Get NC-SI Pass-through Statistics` Control Command and Control Response.
- [ ] Encoding and strict/lenient decoding round-trip the command and response through the public API.
- [ ] The response preserves all pass-through statistics counters as raw integer wire values.
- [ ] Strict Decode validates the response body length against DSP0222 1.2.0 rather than any secondary implementation.
- [ ] Codec CLI parameterized encode subcommands exist for the command and response.
- [ ] Human-readable Decode Output and JSON Decode Output identify the statistics response by standard name and include all counters.
- [ ] Regression tests prove the standard opcode no longer decodes as `RawPayload` when its wire representation is valid.

## Blocked by

None - can start immediately
