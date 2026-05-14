# Opaque Standard Body Descriptors

Status: ready-for-human
Category: architecture

## What to build

Move PLDM-over-NC-SI-over-RBT standard payloads that carry **Opaque Standard Body** data onto **Payload Descriptor** schema. The descriptor should preserve opaque nested bytes, own NC-SI-level standard envelope validation, and keep the project from becoming a nested PLDM codec.

## Acceptance criteria

- [x] **Opaque Standard Body** commands and responses encode and decode through descriptors while preserving opaque nested payload bytes.
- [x] Descriptor validation covers NC-SI-level standard envelope requirements and any allowed empty-body cases without interpreting nested PLDM semantics.
- [x] **Raw Body** fallback remains in codec core for valid unmodeled payloads and does not replace standard opaque payload descriptors.
- [x] The **Codec CLI** uses descriptor metadata for opaque standard payload names, encode parameters, and decode renderings.
- [x] Descriptor, codec, CLI, and coverage tests verify standard opaque payload behavior.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md

## Comments

- Implemented descriptor-backed PLDM-over-NC-SI-over-RBT opaque standard payloads for command/response encode, decode, JSON, human rendering, and CLI encode metadata.
- Preserved codec Raw Body fallback for unmodeled valid payloads while registering standard opaque packet types as modeled descriptors.
- Verified with `python -m unittest`.
