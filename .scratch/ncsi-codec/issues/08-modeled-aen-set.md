# Modeled AEN Set

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add strong API and Codec CLI support for the first-version Modeled AEN Set. Link Status Change, Configuration Required, and Host Network Controller Driver Status Change should encode and decode as Asynchronous Event Notifications, while unmodeled AEN types continue to preserve Raw Body bytes.

## Acceptance criteria

- [x] Strong immutable models exist for Link Status Change, Configuration Required, and Host Network Controller Driver Status Change Asynchronous Event Notifications.
- [x] API supports encoding and decoding modeled Asynchronous Event Notifications.
- [x] CLI supports encoding and decoding modeled Asynchronous Event Notifications.
- [x] Unmodeled AEN types continue to decode as Raw Body when wire-valid.
- [x] AEN bitfields expose raw values, known flags, and unknown masks where applicable.
- [x] CLI decode human and JSON output include AEN type, modeled fields, raw wire values, raw bodies when present, checksum status, and diagnostics when present.
- [x] Tests cover API encode/decode, CLI encode/decode, raw fallback, bitfield interpretation, unknown bit preservation, static vectors, and round trips for the Modeled AEN Set.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
- .scratch/ncsi-codec/issues/03-raw-body-and-unknown-payload-support.md
- .scratch/ncsi-codec/issues/06-link-network-tx-and-aen-enable-commands.md
