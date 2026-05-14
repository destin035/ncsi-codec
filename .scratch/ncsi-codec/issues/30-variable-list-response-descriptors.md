# Variable-list Response Descriptors

Status: ready-for-human
Category: architecture

## What to build

Move variable-list **Control Responses** onto **Payload Descriptor** schema so callers provide list fields while descriptors derive count fields on encode and validate observed count fields on decode. The slice should cover variable MAC address and VLAN tag bodies end-to-end through the **NC-SI Codec** and **Codec CLI**.

## Acceptance criteria

- [x] Public models for migrated variable-list responses expose list fields without requiring callers to supply matching count fields for normal encode paths.
- [x] Descriptors derive count fields during encode and validate or report **Validation Diagnostic** entries for inconsistent observed counts during decode.
- [x] The **Codec CLI** accepts repeated list inputs and renders list values through descriptor metadata.
- [x] Descriptor tests cover count derivation, observed count validation, wire order, and list element widths.
- [x] Codec, CLI, and coverage tests verify the migrated variable-list payloads.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md

## Comments

Implemented and verified on 2026-05-15. `Get Parameters` and `Get MC MAC Address` responses expose list fields with derived count properties, encode/decode through descriptors, validate observed count mismatches in strict and lenient decode, and use descriptor metadata for repeated CLI inputs and decode rendering. Removed unreachable duplicated CLI rendering branches for the migrated responses. Verified with targeted variable-list descriptor/codec/CLI/coverage tests and `python -m unittest`.
