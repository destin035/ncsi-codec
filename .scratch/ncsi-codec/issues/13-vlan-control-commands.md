# VLAN Control Commands

Status: ready-for-agent
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 VLAN control command family: `Set VLAN Filter`, `Enable VLAN`, and `Disable VLAN`, including matching Control Responses. These messages should be treated as part of the Complete Standard Control Command Set, not unknown Raw Body payloads.

## Acceptance criteria

- [ ] Python models exist for all three VLAN Control Commands and their matching Control Responses.
- [ ] Encoding and strict/lenient decoding round-trip each VLAN command and response through the public API.
- [ ] Strict Decode validates known body lengths and reserved fields for the VLAN messages.
- [ ] Lenient Decode preserves best-effort structure and Validation Diagnostics for malformed but inspectable VLAN payloads.
- [ ] Codec CLI parameterized encode subcommands exist for each VLAN command and response.
- [ ] Human-readable Decode Output and JSON Decode Output identify the VLAN messages by standard name and include all modeled wire fields.
- [ ] Regression tests prove these standard opcodes no longer decode as `RawPayload` when their wire representation is valid.

## Blocked by

None - can start immediately
