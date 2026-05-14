# Link, VLAN, MAC, and Flow Descriptors

Status: ready-for-human
Category: architecture

## What to build

Move fixed-field link, VLAN, MAC filter, and flow-control **Control Command** and **Control Response** bodies onto the **Payload Descriptor** seam. This slice should prove that descriptor field schema can own fixed wire layouts, reserved fields, semantic bitfield wrappers, and CLI presentation metadata for configuration-oriented payloads.

## Acceptance criteria

- [x] Link, VLAN, MAC filter, and flow-control payload bodies encode and decode through descriptors while codec core still handles common payload framing.
- [x] Reserved fields in these bodies are owned by descriptors and do not appear as normal public model fields.
- [x] Semantic bitfield wrappers remain available where they carry domain meaning, and descriptor metadata drives their CLI rendering.
- [x] The **Codec CLI** uses descriptor metadata for encode parameters and both decode output formats for this migrated group.
- [x] Descriptor, codec, CLI, and coverage tests verify the migrated payloads without relying on duplicated field tables.

## Blocked by

- .scratch/ncsi-codec/issues/27-lifecycle-and-simple-response-descriptors.md
