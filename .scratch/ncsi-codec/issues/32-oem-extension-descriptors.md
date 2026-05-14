# OEM Extension Descriptors

Status: ready-for-agent
Category: architecture

## What to build

Move **OEM Extension** command and response bodies onto **Payload Descriptor** schema. The descriptor should model the **OEM Envelope**, preserve vendor-specific bytes as **Raw Body**, and keep OEM behavior distinct from unknown-payload fallback.

## Acceptance criteria

- [ ] OEM command and response bodies encode and decode through descriptors while preserving the **IANA Enterprise Number** and uninterpreted OEM bytes.
- [ ] Descriptor behavior models the **OEM Envelope** without introducing a vendor-specific protocol registry.
- [ ] **Raw Body** fallback remains in codec core for valid unmodeled payloads and does not erase modeled OEM descriptor behavior.
- [ ] The **Codec CLI** uses descriptor metadata for OEM encode parameters and decode renderings.
- [ ] Descriptor, codec, CLI, and coverage tests verify OEM descriptor behavior.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
