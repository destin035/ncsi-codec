# Decode Output Presentation From Payload Fields

Status: ready-for-human
Category: architecture

## What to build

Generate default **JSON Decode Output** and **Human-readable Decode Output** from **Payload Fields**. Ordinary fields should use default presentation behavior, while special fields such as semantic bitfields, byte strings, and ASCII names should be able to declare targeted presentation overrides in the field description.

## Acceptance criteria

- [x] Migrated payloads render JSON decode fields from **Payload Field** behavior without a payload-specific JSON function for ordinary fields.
- [x] Migrated payloads render human-readable decode lines from **Payload Field** behavior without a payload-specific human rendering function for ordinary fields.
- [x] Special presentation needs, including at least one semantic bitfield or byte-string field, can be expressed as field-level overrides.
- [x] CLI decode tests verify generated JSON and human-readable output for migrated payloads.

## Blocked by

- .scratch/ncsi-codec/issues/35-payload-field-control-response-tracer.md
