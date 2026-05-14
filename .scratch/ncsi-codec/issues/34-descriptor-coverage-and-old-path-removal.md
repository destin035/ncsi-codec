# Descriptor Coverage and Old Path Removal

Status: ready-for-agent
Category: architecture

## What to build

Finish the **Payload Descriptor** migration by proving every strongly modeled **NC-SI Payload** crosses the descriptor seam and removing obsolete duplicated dispatch, field-list, name-list, and rendering paths. The completed slice should leave descriptor tests, codec tests, CLI tests, and coverage tests as the durable verification surface.

## Acceptance criteria

- [ ] Coverage tests prove every strongly modeled payload in the **Complete Standard Control Command Set**, **Modeled AEN Set**, and **OEM Extension** scope has a descriptor.
- [ ] Codec encode/decode dispatch for strongly modeled payload bodies goes through descriptors rather than parallel hand-maintained branches.
- [ ] **Codec CLI** encode and decode rendering use descriptor metadata instead of duplicated protocol classification and presentation tables.
- [ ] Obsolete tests that only protected old shallow modules are deleted or rewritten at the descriptor seam.
- [ ] **Raw Body** fallback remains covered for valid unmodeled commands, responses, and AEN types.

## Blocked by

- .scratch/ncsi-codec/issues/27-lifecycle-and-simple-response-descriptors.md
- .scratch/ncsi-codec/issues/28-link-vlan-mac-and-flow-descriptors.md
- .scratch/ncsi-codec/issues/29-statistics-descriptors-and-derived-fields.md
- .scratch/ncsi-codec/issues/30-variable-list-response-descriptors.md
- .scratch/ncsi-codec/issues/31-opaque-standard-body-descriptors.md
- .scratch/ncsi-codec/issues/32-oem-extension-descriptors.md
- .scratch/ncsi-codec/issues/33-modeled-aen-descriptors.md
