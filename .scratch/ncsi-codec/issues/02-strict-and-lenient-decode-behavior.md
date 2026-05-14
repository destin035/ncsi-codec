# Strict and Lenient Decode Behavior

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Extend the tracer foundation with the agreed Strict Decode and Lenient Decode behavior across API and Codec CLI. Malformed NC-SI Payloads should fail loudly by default, while explicit lenient mode preserves best-effort decoded structure, Validation Diagnostics, raw bodies, and trailing bytes when enough header information exists.

## Acceptance criteria

- [x] A stable codec error hierarchy exists with base, decode, encode, and validation failure categories.
- [x] Strict Decode rejects invalid checksums, inconsistent payload lengths, illegal reserved fields, invalid known-body lengths, and trailing bytes.
- [x] Lenient Decode returns Validation Diagnostics and preserves best-effort decoded structure for malformed-but-identifiable payloads.
- [x] Inputs too truncated to identify the minimum payload structure fail even in Lenient Decode.
- [x] Decoded result metadata includes trailing bytes, with strict success requiring it to be empty.
- [x] Checksum Override exists only as an explicit low-level path for negative tests.
- [x] CLI supports explicit lenient decode behavior and reports protocol failures with stdout/stderr and exit codes matching the PRD.
- [x] Tests cover strict failures, lenient diagnostics, too-truncated input, trailing bytes, checksum mismatch, length mismatch, reserved-field violations, checksum override, and CLI error behavior.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
