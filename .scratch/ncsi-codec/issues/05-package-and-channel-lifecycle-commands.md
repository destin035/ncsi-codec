# Package and Channel Lifecycle Commands

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add strong API and Codec CLI support for the package and channel lifecycle portion of the Bring-up Command Set. The slice should cover Clear Initial State, Select Package, Deselect Package, Enable Channel, Disable Channel, and Reset Channel as complete encode/decode paths with matching Control Responses and identifier validation.

## Acceptance criteria

- [x] Strong immutable models exist for Clear Initial State, Select Package, Deselect Package, Enable Channel, Disable Channel, and Reset Channel Control Commands.
- [x] Strong immutable models exist for matching Control Responses for each lifecycle command.
- [x] Package, Channel, and Instance ID handling follows the agreed explicit model and validation behavior.
- [x] The codec does not allocate Instance IDs or maintain package/channel session state.
- [x] CLI exposes Command Encode Subcommands for each lifecycle command.
- [x] CLI decode human and JSON output include command names, identifiers, Response Result, raw wire values, and checksum status.
- [x] Tests cover API encode/decode, CLI encode/decode, identifier validation, failing Response Result decode, static vectors, and round trips for each lifecycle command.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
