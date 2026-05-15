# Ordinary Payload Shape Contract Matrix

Status: ready-for-human
Category: architecture

## What to build

Expand the descriptor contract harness across the current **Ordinary Modeled Payload** body shapes so each ordinary shape has focused end-to-end coverage through descriptor behavior, public codec behavior, and representative **Codec CLI** rendering behavior.

## Acceptance criteria

- [x] Contract cases cover empty command, reserved-plus-byte command, u32 command, fixed-field command, simple response, fixed-field response, statistics response, repeated-field response, and ordinary AEN shapes where present.
- [x] Each case name identifies the payload and body shape so failures localise cleanly.
- [x] Descriptor metadata assertions cover field order, width, reserved fields, encode parameters, and presentation metadata where applicable.
- [x] Strict and lenient body validation are covered for at least one representative reserved-field shape and one representative repeated-field shape.
- [x] Existing behavior remains unchanged for the public Python API and **Codec CLI**.

## Agent Brief

**Summary:** Ordinary payload shape contract matrix is implemented and ready for maintainer review.

**Current behavior:**
`tests/test_descriptor_contracts.py` now covers representative **Ordinary Modeled Payload** shapes for empty commands, reserved-plus-byte commands, u32 commands, fixed-field commands, simple responses, fixed-field responses, statistics responses, repeated-field responses, and ordinary AEN bodies. Each case identifies the payload and body shape in the parametrized test ID, verifies descriptor metadata, body encode/decode behavior, public codec round-trip behavior, **Codec CLI** encode equivalence, parsed **JSON Decode Output**, and selected **Human-readable Decode Output** lines.

**Validation coverage:**
Strict and lenient descriptor body validation are covered for `Enable VLAN` reserved-field behavior and `Get MC MAC Address` repeated-field count behavior.

**Verification:**
- [x] `uv run pytest tests/test_descriptor_contracts.py -q` passes.
- [x] `uv run pytest -q` passes.

## Blocked by

- .scratch/ncsi-codec/issues/40-descriptor-contract-harness-tracer.md
