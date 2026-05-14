# Statistics Descriptors and Derived Fields

Status: ready-for-agent
Category: architecture

## What to build

Move statistics **Control Command** and **Control Response** bodies onto **Payload Descriptor** schema so counter order, wire width, model mapping, and presentation labels have one source of truth. This slice should remove duplicated statistics field lists between codec behavior and CLI rendering while preserving full encode/decode coverage.

## Acceptance criteria

- [ ] Statistics commands and responses encode and decode through descriptors.
- [ ] Counter field order and wire widths are defined once in descriptor schema and used by codec behavior and **Codec CLI** rendering.
- [ ] **JSON Decode Output** and **Human-readable Decode Output** preserve the statistics counters and labels through descriptor metadata.
- [ ] Descriptor tests cover counter order, counter widths, and body length for each statistics response shape.
- [ ] Codec, CLI, and coverage tests verify the migrated statistics payloads and no duplicated statistics field tables remain necessary.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
