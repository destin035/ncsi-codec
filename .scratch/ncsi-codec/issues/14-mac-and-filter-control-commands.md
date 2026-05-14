# MAC and Filter Control Commands

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 MAC and filtering control command family: `Set MAC Address`, `Enable Broadcast Filtering`, `Disable Broadcast Filtering`, `Enable Global Multicast Filtering`, and `Disable Global Multicast Filtering`, including matching Control Responses. Keep public fields wire-first: MAC addresses as bytes, compound mode fields as raw integers, and semantic interpretation only where already established by the project.

## Acceptance criteria

- [x] Python models exist for all five MAC/filter Control Commands and their matching Control Responses.
- [x] Encoding and strict/lenient decoding round-trip each MAC/filter command and response through the public API.
- [x] `Set MAC Address` validates six-byte MAC address inputs during encoding.
- [x] Strict Decode validates known body lengths and reserved fields for the MAC/filter messages.
- [x] Codec CLI parameterized encode subcommands exist for each MAC/filter command and response.
- [x] CLI input accepts MAC addresses in colon notation where a MAC address is parameterized.
- [x] Human-readable Decode Output and JSON Decode Output identify each MAC/filter message by standard name and include all modeled wire fields.
- [x] Regression tests prove these standard opcodes no longer decode as `RawPayload` when their wire representation is valid.

## Blocked by

None - can start immediately
