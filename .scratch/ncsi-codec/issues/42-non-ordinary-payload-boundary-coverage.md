# Non-Ordinary Payload Boundary Coverage

Status: ready-for-human
Category: architecture

## What to build

Add focused coverage proving that payloads outside **Ordinary Modeled Payload** handling remain intentionally custom. The coverage should make the boundary explicit for **OEM Extensions**, **Opaque Standard Bodies**, multi-list response bodies such as `Get Parameters`, and bodies with descriptor-inexpressible bit-level reserved rules.

## Acceptance criteria

- [x] Tests identify representative non-ordinary payloads and document why each is outside the ordinary field-driven path.
- [x] **OEM Extension** coverage proves **OEM Envelope** handling and preserved **Raw Body** behavior remain custom.
- [x] **Opaque Standard Body** coverage proves nested protocol bytes remain preserved without PLDM parsing.
- [x] Multi-list response coverage proves list count validation remains correct for `Get Parameters`.
- [x] Special bit-level reserved-rule coverage proves the custom validation remains intentional and exercised.

## Agent Brief

**Summary:** Non-ordinary payload boundary coverage is implemented and ready for maintainer review.

**Current behavior:**
`tests/test_non_ordinary_payload_boundaries.py` identifies representative payloads outside the **Ordinary Modeled Payload** contract matrix and documents the reason each stays custom. The coverage exercises `OEM`, `PLDM Request over NC-SI over RBT`, `Get Parameters`, and `Send NC PLDM Reply` through descriptor seams and public codec behavior where appropriate.

**Boundary coverage:**
- `OEM` proves **OEM Envelope** handling and preserved **Raw Body** behavior remain custom.
- `PLDM Request over NC-SI over RBT` proves **Opaque Standard Body** bytes stay preserved without nested PLDM parsing.
- `Get Parameters` proves multi-list count validation remains custom and works in strict and lenient decode.
- `Send NC PLDM Reply` proves bit-level reserved flag validation remains custom and works in strict and lenient decode.

**Verification:**
- [x] `uv run pytest tests/test_non_ordinary_payload_boundaries.py -q` passes.
- [x] `uv run pytest tests/test_descriptor_contracts.py -q` passes.
- [x] `uv run pytest -q` passes.

## Blocked by

- .scratch/ncsi-codec/issues/40-descriptor-contract-harness-tracer.md
