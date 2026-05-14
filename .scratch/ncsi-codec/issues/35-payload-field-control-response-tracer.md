# Payload Field Control Response Tracer

Status: ready-for-human
Category: architecture

## What to build

Introduce the first **Payload Field** tracer through one ordinary **Control Response** so a **Payload Descriptor** can derive body encoding, body decoding, **Codec CLI** encode parameters, **JSON Decode Output**, and **Human-readable Decode Output** from the field description rather than from separate hand-written functions. Keep the existing descriptor path working for payloads that have not moved to **Payload Fields** yet.

## Acceptance criteria

- [x] One ordinary **Control Response** is described with **Payload Fields** and still round-trips through `encode_payload` and `decode_payload`.
- [x] The **Codec CLI** encodes that response from generated parameter behavior and decodes it with generated JSON and human-readable presentation.
- [x] Existing **Payload Descriptor** behavior remains available for unmigrated payloads.
- [x] Tests exercise the new **Payload Field** seam as the durable test surface rather than asserting on internal helper functions.

## Blocked by

None - can start immediately
