# OEM Command and Response Envelopes

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add OEM Control Command and OEM Control Response support using the agreed OEM Envelope model. The implementation should model IANA Enterprise Number as a 24-bit vendor identifier, preserve all vendor-specific bytes after the standard OEM Envelope as Raw Body, and avoid registry, plugin, vendor-name mapping, and OEM AEN support.

## Acceptance criteria

- [ ] Strong immutable models exist for OEM Control Commands and OEM Control Responses.
- [ ] OEM Envelope includes IANA Enterprise Number with 24-bit range validation.
- [ ] Bytes after the standard OEM Envelope are preserved as uninterpreted Raw Body.
- [ ] API supports encoding and decoding OEM Control Commands and OEM Control Responses.
- [ ] CLI supports encoding and decoding OEM Control Commands and OEM Control Responses.
- [ ] CLI accepts IANA Enterprise Number as decimal or `0x` hex input.
- [ ] CLI human output displays IANA Enterprise Number as decimal and fixed-width hex.
- [ ] JSON output represents IANA Enterprise Number in a stable structured form and raw OEM payload bytes as lowercase continuous hex.
- [ ] No OEM extension registry, plugin mechanism, vendor-name mapping, or strongly modeled OEM AEN behavior is introduced.
- [ ] Tests cover API encode/decode, CLI encode/decode, IANA range validation, raw vendor payload preservation, JSON/human output, and absence of registry assumptions.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
- .scratch/ncsi-codec/issues/03-raw-body-and-unknown-payload-support.md
