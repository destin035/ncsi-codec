# Descriptor Migration Quality Gate

Status: ready-for-agent
Category: architecture

## What to build

Make the **Ordinary Modeled Payload** migration verifiable through the descriptor contract matrix rather than through duplicated shallow tests. The completed slice should establish a clear quality gate for migrated payloads and a short, explicit list of remaining custom descriptor implementations with their non-ordinary rationale.

## Acceptance criteria

- [ ] Migrated **Ordinary Modeled Payloads** are covered by descriptor contract matrix cases for their body shape.
- [ ] The migration issue can be verified by contract coverage rather than only by per-payload golden examples.
- [ ] Remaining custom descriptor implementations are listed by payload category and tied to the documented non-ordinary boundary.
- [ ] Coverage still proves every strongly modeled payload has a **Payload Descriptor** and still crosses the descriptor seam.
- [ ] Public Python API and **Codec CLI** behavior remain stable unless a separate breaking-change issue explicitly says otherwise.

## Blocked by

- .scratch/ncsi-codec/issues/41-ordinary-payload-shape-contract-matrix.md
- .scratch/ncsi-codec/issues/39-migrate-ordinary-payload-descriptors-to-payload-fields.md
