# Ordinary Payload Shape Contract Matrix

Status: ready-for-agent
Category: architecture

## What to build

Expand the descriptor contract harness across the current **Ordinary Modeled Payload** body shapes so each ordinary shape has focused end-to-end coverage through descriptor behavior, public codec behavior, and representative **Codec CLI** rendering behavior.

## Acceptance criteria

- [ ] Contract cases cover empty command, reserved-plus-byte command, u32 command, fixed-field command, simple response, fixed-field response, statistics response, repeated-field response, and ordinary AEN shapes where present.
- [ ] Each case name identifies the payload and body shape so failures localise cleanly.
- [ ] Descriptor metadata assertions cover field order, width, reserved fields, encode parameters, and presentation metadata where applicable.
- [ ] Strict and lenient body validation are covered for at least one representative reserved-field shape and one representative repeated-field shape.
- [ ] Existing behavior remains unchanged for the public Python API and **Codec CLI**.

## Blocked by

- .scratch/ncsi-codec/issues/40-descriptor-contract-harness-tracer.md
