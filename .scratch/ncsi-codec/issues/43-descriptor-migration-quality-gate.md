# Descriptor Migration Quality Gate

Status: ready-for-human
Category: architecture

## What to build

Make the **Ordinary Modeled Payload** migration verifiable through the descriptor contract matrix rather than through duplicated shallow tests. The completed slice should establish a clear quality gate for migrated payloads and a short, explicit list of remaining custom descriptor implementations with their non-ordinary rationale.

## Acceptance criteria

- [x] Migrated **Ordinary Modeled Payloads** are covered by descriptor contract matrix cases for their body shape.
- [x] The migration issue can be verified by contract coverage rather than only by per-payload golden examples.
- [x] Remaining custom descriptor implementations are listed by payload category and tied to the documented non-ordinary boundary.
- [x] Coverage still proves every strongly modeled payload has a **Payload Descriptor** and still crosses the descriptor seam.
- [x] Public Python API and **Codec CLI** behavior remain stable unless a separate breaking-change issue explicitly says otherwise.

## Agent Brief

**Summary:** Descriptor migration quality gate is implemented and ready for maintainer review.

**Current behavior:**
`tests/test_descriptor_contracts.py` now fails if any descriptor migrated to **Payload Fields** is missing from the **Ordinary Modeled Payload** contract matrix. The matrix includes migrated byte-string and bitfield shapes through `Set MAC Address` and `Get Link Status`, alongside the existing ordinary body shapes.

`ncsi_codec._payload_descriptors.non_ordinary_payload_boundaries()` lists each remaining non-ordinary custom descriptor implementation by category and rationale: **OEM Extension**, **Opaque Standard Body**, multi-list response body, and bit-level reserved rule. `tests/test_non_ordinary_payload_boundaries.py` verifies that list and keeps the boundary examples exercised.

`tests/test_complete_standard_opcode_coverage.py` still proves every strongly modeled payload has a **Payload Descriptor** and now also verifies that each strongly modeled payload crosses the descriptor body seam by comparing public codec body bytes with `descriptor.encode_body()` and decoding the same body through the descriptor.

**Verification:**
- [x] `uv run pytest tests/test_descriptor_contracts.py -q` passes.
- [x] `uv run pytest tests/test_non_ordinary_payload_boundaries.py -q` passes.
- [x] `uv run pytest tests/test_complete_standard_opcode_coverage.py -q` passes.
- [x] `uv run pytest -q` passes.

## Blocked by

- .scratch/ncsi-codec/issues/41-ordinary-payload-shape-contract-matrix.md
- .scratch/ncsi-codec/issues/39-migrate-ordinary-payload-descriptors-to-payload-fields.md
