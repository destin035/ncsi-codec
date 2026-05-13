# Discovery and Capabilities Commands

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add strong API and Codec CLI support for the discovery and capabilities portion of the Bring-up Command Set beyond the Get Version ID tracer. Get Capabilities and Get Parameters should encode and decode through the same API and CLI paths, including matching Control Responses, Response Result handling, command-specific response bodies, flags, and tests.

## Acceptance criteria

- [ ] Strong immutable models exist for Get Capabilities and Get Parameters Control Commands.
- [ ] Strong immutable models exist for matching Get Capabilities and Get Parameters Control Responses.
- [ ] Response Result is decoded as protocol data, including failing results that must not raise decode exceptions.
- [ ] Command-specific response bodies expose documented fields while preserving raw wire values where appropriate.
- [ ] CLI exposes Command Encode Subcommands for Get Capabilities and Get Parameters.
- [ ] CLI decode human and JSON output include response fields, raw wire values, flags, and checksum status.
- [ ] Tests cover API encode/decode, CLI encode/decode, failing Response Result decode, static vectors, and round trips for both commands.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
