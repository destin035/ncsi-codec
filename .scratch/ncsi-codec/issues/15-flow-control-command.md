# Flow Control Command

Status: ready-for-agent
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 `Set NC-SI Flow Control` Control Command and matching Control Response. The flow-control mode should be exposed as a raw wire integer in both the Python API and Codec CLI.

## Acceptance criteria

- [ ] Python models exist for `Set NC-SI Flow Control` Control Command and Control Response.
- [ ] Encoding and strict/lenient decoding round-trip the command and response through the public API.
- [ ] Strict Decode validates known body length and reserved fields for the command and response.
- [ ] Codec CLI parameterized encode subcommands exist for the command and response.
- [ ] Human-readable Decode Output and JSON Decode Output identify the message by standard name and include the raw flow-control mode.
- [ ] Regression tests prove the standard opcode no longer decodes as `RawPayload` when its wire representation is valid.

## Blocked by

None - can start immediately
