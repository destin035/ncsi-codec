# Get Version ID Codec Tracer

Status: ready-for-human

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Establish the NC-SI Codec and Codec CLI foundation by implementing one complete end-to-end tracer for Get Version ID. The slice should prove immutable Python models, encode/decode entry points, checksum derivation and validation, CLI encode/decode behavior, JSON Decode Output, Human-readable Decode Output, packaging entry points, tests, and initial README examples through a narrow but complete Control Command and matching Control Response path.

## Acceptance criteria

- [x] Python 3.9 standard-library-only package structure exists with importable API entry points for encoding and decoding NC-SI Payloads.
- [x] Immutable models exist for Package, Channel, Instance ID, decoded result metadata, Get Version ID Control Command, and matching Control Response.
- [x] Encoding Get Version ID through the API returns deterministic NC-SI Payload bytes with an automatically derived Wire Checksum.
- [x] Decoding a valid Get Version ID Control Command and Control Response returns structured models plus raw payload bytes and Wire Checksum status.
- [x] The Codec CLI exposes parameterized kebab-case subcommands for encoding Get Version ID and decoding payload hex.
- [x] CLI decode supports complete Human-readable Decode Output by default and JSON Decode Output when explicitly requested.
- [x] CLI encode outputs normalized lowercase continuous hex by default.
- [x] Console script metadata exposes `ncsi-codec`, and module execution reaches the same CLI implementation.
- [x] Tests cover API encode/decode, CLI encode/decode, JSON output, human output smoke behavior, checksum success, and CLI/API equivalence for Get Version ID.
- [x] README includes initial API and CLI examples for the implemented tracer without claiming unsupported commands are complete.

## Blocked by

None - can start immediately
