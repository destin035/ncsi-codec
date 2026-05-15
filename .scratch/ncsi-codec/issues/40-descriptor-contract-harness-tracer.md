# Descriptor Contract Harness Tracer

Status: ready-for-agent
Category: architecture

## What to build

Introduce the first table-driven descriptor contract test for one representative **Ordinary Modeled Payload**. The slice should prove that descriptor metadata, body encoding and decoding, codec round-trip behavior, **Codec CLI** JSON output, and **Human-readable Decode Output** can be verified at the descriptor seam with failures localised to the layer under test.

## Acceptance criteria

- [ ] One representative **Ordinary Modeled Payload** is covered by a descriptor contract case that names the payload and body shape.
- [ ] The contract verifies descriptor metadata and body encode/decode behavior separately from codec-core framing.
- [ ] The contract verifies public codec round-trip behavior without relying on a long golden hex assertion as the primary check.
- [ ] The contract verifies **Codec CLI** JSON output by parsing structured JSON before assertion.
- [ ] The contract verifies **Human-readable Decode Output** by checking selected semantic lines rather than duplicating the full rendering.

## Blocked by

None - can start immediately
