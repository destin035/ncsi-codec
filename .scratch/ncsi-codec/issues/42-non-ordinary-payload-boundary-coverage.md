# Non-Ordinary Payload Boundary Coverage

Status: ready-for-agent
Category: architecture

## What to build

Add focused coverage proving that payloads outside **Ordinary Modeled Payload** handling remain intentionally custom. The coverage should make the boundary explicit for **OEM Extensions**, **Opaque Standard Bodies**, multi-list response bodies such as `Get Parameters`, and bodies with descriptor-inexpressible bit-level reserved rules.

## Acceptance criteria

- [ ] Tests identify representative non-ordinary payloads and document why each is outside the ordinary field-driven path.
- [ ] **OEM Extension** coverage proves **OEM Envelope** handling and preserved **Raw Body** behavior remain custom.
- [ ] **Opaque Standard Body** coverage proves nested protocol bytes remain preserved without PLDM parsing.
- [ ] Multi-list response coverage proves list count validation remains correct for `Get Parameters`.
- [ ] Special bit-level reserved-rule coverage proves the custom validation remains intentional and exercised.

## Blocked by

- .scratch/ncsi-codec/issues/40-descriptor-contract-harness-tracer.md
