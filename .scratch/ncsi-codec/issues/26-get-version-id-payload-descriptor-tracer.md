# Get Version ID Payload Descriptor Tracer

Status: ready-for-agent
Category: architecture

## What to build

Introduce the first package-internal **Payload Descriptor** path for Get Version ID so one **Control Command** and one **Control Response** prove the descriptor seam end-to-end. The **NC-SI Codec** should use the descriptor for body encode/decode, the **Codec CLI** should use the same descriptor metadata for encode parameters and decode output, and tests should treat the descriptor interface as the primary test surface.

## Acceptance criteria

- [ ] Get Version ID command and response encode/decode through **Payload Descriptor** body behavior while codec core still owns header, padding, **Wire Checksum**, **Package**, **Channel**, and **Instance ID** handling.
- [ ] The **Codec CLI** uses descriptor metadata for Get Version ID command/response names, encode parameter handling, **JSON Decode Output**, and **Human-readable Decode Output**.
- [ ] Descriptor tests cover the Get Version ID wire field order, field widths, reserved field ownership, and body length expectations.
- [ ] Codec tests still cover strict and lenient decode behavior for Get Version ID through the public codec entry points.
- [ ] CLI tests verify the descriptor-driven command encode path and both decode renderings.
- [ ] Coverage tests can observe that Get Version ID command and response have descriptors.

## Blocked by

None - can start immediately
