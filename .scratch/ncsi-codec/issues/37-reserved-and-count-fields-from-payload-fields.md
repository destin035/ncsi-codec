# Reserved And Count Fields From Payload Fields

Status: ready-for-human
Category: architecture

## What to build

Derive reserved-field and count-field behavior from **Payload Fields** so public models do not expose reserved fields or derivable count fields. The **Payload Descriptor** should own strict and lenient validation for these wire facts while keeping list-valued **Control Response** bodies equivalent across the Python API and **Codec CLI**.

## Acceptance criteria

- [x] Migrated payloads do not expose reserved fields in their public model shape.
- [x] Migrated variable-list responses derive count fields from the corresponding model lists during encoding.
- [x] Decoding validates reserved fields and count/list consistency in strict and lenient modes through descriptor-owned behavior.
- [x] Tests cover at least one reserved-field payload and one count-field payload through public codec or CLI entry points.

## Blocked by

- .scratch/ncsi-codec/issues/35-payload-field-control-response-tracer.md
