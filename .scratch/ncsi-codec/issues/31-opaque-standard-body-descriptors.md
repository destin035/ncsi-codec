# Opaque Standard Body Descriptors

Status: ready-for-agent
Category: architecture

## What to build

Move PLDM-over-NC-SI-over-RBT standard payloads that carry **Opaque Standard Body** data onto **Payload Descriptor** schema. The descriptor should preserve opaque nested bytes, own NC-SI-level standard envelope validation, and keep the project from becoming a nested PLDM codec.

## Acceptance criteria

- [ ] **Opaque Standard Body** commands and responses encode and decode through descriptors while preserving opaque nested payload bytes.
- [ ] Descriptor validation covers NC-SI-level standard envelope requirements and any allowed empty-body cases without interpreting nested PLDM semantics.
- [ ] **Raw Body** fallback remains in codec core for valid unmodeled payloads and does not replace standard opaque payload descriptors.
- [ ] The **Codec CLI** uses descriptor metadata for opaque standard payload names, encode parameters, and decode renderings.
- [ ] Descriptor, codec, CLI, and coverage tests verify standard opaque payload behavior.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
