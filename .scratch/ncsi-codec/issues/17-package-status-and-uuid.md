# Package Status and UUID

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 package-level `Get Package Status` and `Get Package UUID` Control Commands and matching Control Responses. Public payload models should still carry explicit Package, Channel, and Instance ID values; the codec must not infer package-level addressing or allocate identifiers.

## Acceptance criteria

- [x] Python models exist for `Get Package Status` and `Get Package UUID` Control Commands and Control Responses.
- [x] Encoding and strict/lenient decoding round-trip both commands and responses through the public API.
- [x] `Get Package Status` response preserves the hardware arbitration status field as a raw integer value.
- [x] `Get Package UUID` response preserves the UUID bytes without introducing a UUID dependency or alternate representation.
- [x] Strict Decode validates known body lengths and reserved fields for the package-level messages.
- [x] Codec CLI parameterized encode subcommands exist for both commands and responses.
- [x] Human-readable Decode Output and JSON Decode Output identify both messages by standard name and include all modeled fields.
- [x] Regression tests prove these standard opcodes no longer decode as `RawPayload` when their wire representation is valid.

## Blocked by

None - can start immediately
