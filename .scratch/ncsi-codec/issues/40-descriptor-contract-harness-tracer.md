# Descriptor Contract Harness Tracer

Status: ready-for-human
Category: architecture

## What to build

Introduce the first table-driven descriptor contract test for one representative **Ordinary Modeled Payload**. The slice should prove that descriptor metadata, body encoding and decoding, codec round-trip behavior, **Codec CLI** JSON output, and **Human-readable Decode Output** can be verified at the descriptor seam with failures localised to the layer under test.

## Acceptance criteria

- [x] One representative **Ordinary Modeled Payload** is covered by a descriptor contract case that names the payload and body shape.
- [x] The contract verifies descriptor metadata and body encode/decode behavior separately from codec-core framing.
- [x] The contract verifies public codec round-trip behavior without relying on a long golden hex assertion as the primary check.
- [x] The contract verifies **Codec CLI** JSON output by parsing structured JSON before assertion.
- [x] The contract verifies **Human-readable Decode Output** by checking selected semantic lines rather than duplicating the full rendering.

## Agent Brief

**Summary:** Descriptor contract harness tracer is implemented and ready for maintainer review.

**Current behavior:**
`tests/test_descriptor_contracts.py` defines a table-driven **Ordinary Modeled Payload** contract case for `Get Package Status` as a fixed-field response. The harness verifies descriptor metadata, descriptor body encode/decode behavior, public codec round-trip behavior, parsed **Codec CLI** JSON decode output, and selected **Human-readable Decode Output** lines.

**Verification:**
- [x] `uv run pytest tests/test_descriptor_contracts.py -q` passes.
- [x] `uv run pytest -q` passes.

## Blocked by

None - can start immediately
