# Complete Standard Command Docs and Coverage

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Finalize the Complete Standard Control Command Set expansion so the NC-SI Codec documentation, CLI help, test coverage, and domain language match ADR 0002. This slice should verify that all DSP0222 NC-SI 1.2.0 standard command and response opcodes are either strongly modeled standard messages or explicitly documented OEM/opaque standard cases, while unknown future opcodes still use Raw Body fallback.

## Acceptance criteria

- [x] README documents the Complete Standard Control Command Set scope and no longer describes the implementation as Bring-up Command Set-only.
- [x] README documents Opaque Standard Body behavior for PLDM-over-NC-SI-over-RBT messages and distinguishes it from Raw Body fallback.
- [x] CLI help exposes parameterized encode paths for all strongly modeled standard commands and responses.
- [x] Tests assert that every DSP0222 NC-SI 1.2.0 standard command and response opcode has the expected modeled decode behavior.
- [x] Tests assert that unknown future command, response, and AEN payloads still decode with Raw Body when wire-valid.
- [x] Documentation terminology follows `CONTEXT.md` and ADR 0002.
- [x] Full regression suite passes after all Complete Standard Control Command Set slices land.

## Comments

- Finalized Complete Standard Control Command Set documentation and coverage. Added public CLI help/encode coverage, exhaustive standard opcode decode coverage, future raw-fallback regression coverage, and corrected Get MC MAC Address to DSP0222 opcodes `0x58/0xD8`. Verified with `python -m unittest discover`.

## Blocked by

- .scratch/ncsi-codec/issues/13-vlan-control-commands.md
- .scratch/ncsi-codec/issues/14-mac-and-filter-control-commands.md
- .scratch/ncsi-codec/issues/15-flow-control-command.md
- .scratch/ncsi-codec/issues/16-pass-through-statistics.md
- .scratch/ncsi-codec/issues/17-package-status-and-uuid.md
- .scratch/ncsi-codec/issues/18-variable-parameter-and-mc-mac-responses.md
- .scratch/ncsi-codec/issues/19-pldm-rbt-opaque-standard-messages.md
