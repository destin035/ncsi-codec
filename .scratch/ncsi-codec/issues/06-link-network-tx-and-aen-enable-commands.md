# Link, Network TX, and AEN Enable Commands

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add strong API and Codec CLI support for the link configuration, link status, network transmit control, and AEN enablement portion of the Bring-up Command Set. The slice should include Set Link, Get Link Status, Disable Channel Network TX, Enable Channel Network TX, and AEN Enable, including bitfield raw values, known flags, and unknown masks.

## Acceptance criteria

- [ ] Strong immutable models exist for Set Link, Get Link Status, Disable Channel Network TX, Enable Channel Network TX, and AEN Enable Control Commands.
- [ ] Strong immutable models exist for matching Control Responses for each command.
- [ ] Link status and related bitfields expose raw integer values, interpreted known flags, and unknown masks.
- [ ] CLI exposes Command Encode Subcommands for each command in this slice.
- [ ] CLI decode human and JSON output include bitfield raw values, known flags, unknown masks, Response Result, and checksum status.
- [ ] Tests cover API encode/decode, CLI encode/decode, bitfield interpretation, unknown bit preservation, failing Response Result decode, static vectors, and round trips for each command.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
- .scratch/ncsi-codec/issues/03-raw-body-and-unknown-payload-support.md
