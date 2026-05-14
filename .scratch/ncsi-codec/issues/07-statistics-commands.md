# Statistics Commands

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add strong API and Codec CLI support for the statistics portion of the Bring-up Command Set. Get Controller Packet Statistics and Get NC-SI Statistics should encode and decode through the same API and CLI paths, including matching Control Responses, counter fields, Response Result behavior, and tests.

## Acceptance criteria

- [x] Strong immutable models exist for Get Controller Packet Statistics and Get NC-SI Statistics Control Commands.
- [x] Strong immutable models exist for matching Control Responses and their statistics counter fields.
- [x] Response Result is decoded as protocol data, including failing results that must not raise decode exceptions.
- [x] CLI exposes Command Encode Subcommands for both statistics commands.
- [x] CLI decode human and JSON output include counter fields, raw wire values, Response Result, and checksum status.
- [x] Tests cover API encode/decode, CLI encode/decode, failing Response Result decode, static vectors, and round trips for both statistics commands.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
