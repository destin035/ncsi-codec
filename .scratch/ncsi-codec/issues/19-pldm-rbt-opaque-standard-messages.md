# PLDM RBT Opaque Standard Messages

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong NC-SI message modeling for the DSP0222 NC-SI 1.2.0 PLDM-over-NC-SI-over-RBT standard opcodes: `PLDM Request over NC-SI over RBT`, `Query Pending NC PLDM Request`, and `Send NC PLDM Reply`, including matching Control Responses. Model each opcode as its own standard command or response while preserving nested PLDM data as an Opaque Standard Body rather than parsing PLDM semantics.

## Acceptance criteria

- [x] Independent Python models exist for each PLDM/RBT standard Control Command and Control Response.
- [x] Encoding and strict/lenient decoding round-trip each PLDM/RBT standard message through the public API.
- [x] Nested PLDM bytes are preserved as opaque bytes and are not interpreted as PLDM protocol data.
- [x] Strict Decode validates NC-SI standard envelope lengths and reserved fields for each opaque standard message.
- [x] Codec CLI parameterized encode subcommands exist for each PLDM/RBT command and response, with opaque body input as hex where applicable.
- [x] Human-readable Decode Output and JSON Decode Output identify each standard opcode by name and distinguish Opaque Standard Body from Raw Body fallback.
- [x] Regression tests prove these standard opcodes no longer decode as `RawPayload` when their NC-SI wire representation is valid.

## Comments

- Implemented PLDM/RBT opaque standard message models, public API encode/decode support, CLI encode/decode rendering, strict validation, and regression coverage. Verified with `python -m unittest discover`.

## Blocked by

None - can start immediately
