# Statistics Descriptors and Derived Fields

Status: ready-for-human
Category: architecture

## What to build

Move statistics **Control Command** and **Control Response** bodies onto **Payload Descriptor** schema so counter order, wire width, model mapping, and presentation labels have one source of truth. This slice should remove duplicated statistics field lists between codec behavior and CLI rendering while preserving full encode/decode coverage.

## Acceptance criteria

- [x] Statistics commands and responses encode and decode through descriptors.
- [x] Counter field order and wire widths are defined once in descriptor schema and used by codec behavior and **Codec CLI** rendering.
- [x] **JSON Decode Output** and **Human-readable Decode Output** preserve the statistics counters and labels through descriptor metadata.
- [x] Descriptor tests cover counter order, counter widths, and body length for each statistics response shape.
- [x] Codec, CLI, and coverage tests verify the migrated statistics payloads and no duplicated statistics field tables remain necessary.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md

## Comments

Implemented in this working tree. Statistics commands and responses now have Payload Descriptors; codec encode/decode, CLI encode arguments, JSON output, and human-readable output use descriptor metadata for counter order, widths, and labels. Verified with `python -m unittest`.

Verified on 2026-05-15. Targeted descriptor/statistics/CLI/coverage tests and the full unittest suite pass; no code changes were needed beyond moving this issue to human review.
