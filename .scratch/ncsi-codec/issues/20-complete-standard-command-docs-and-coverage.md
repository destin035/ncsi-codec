# Complete Standard Command Docs and Coverage

Status: ready-for-agent
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Finalize the Complete Standard Control Command Set expansion so the NC-SI Codec documentation, CLI help, test coverage, and domain language match ADR 0002. This slice should verify that all DSP0222 NC-SI 1.2.0 standard command and response opcodes are either strongly modeled standard messages or explicitly documented OEM/opaque standard cases, while unknown future opcodes still use Raw Body fallback.

## Acceptance criteria

- [ ] README documents the Complete Standard Control Command Set scope and no longer describes the implementation as Bring-up Command Set-only.
- [ ] README documents Opaque Standard Body behavior for PLDM-over-NC-SI-over-RBT messages and distinguishes it from Raw Body fallback.
- [ ] CLI help exposes parameterized encode paths for all strongly modeled standard commands and responses.
- [ ] Tests assert that every DSP0222 NC-SI 1.2.0 standard command and response opcode has the expected modeled decode behavior.
- [ ] Tests assert that unknown future command, response, and AEN payloads still decode with Raw Body when wire-valid.
- [ ] Documentation terminology follows `CONTEXT.md` and ADR 0002.
- [ ] Full regression suite passes after all Complete Standard Control Command Set slices land.

## Blocked by

- .scratch/ncsi-codec/issues/13-vlan-control-commands.md
- .scratch/ncsi-codec/issues/14-mac-and-filter-control-commands.md
- .scratch/ncsi-codec/issues/15-flow-control-command.md
- .scratch/ncsi-codec/issues/16-pass-through-statistics.md
- .scratch/ncsi-codec/issues/17-package-status-and-uuid.md
- .scratch/ncsi-codec/issues/18-variable-parameter-and-mc-mac-responses.md
- .scratch/ncsi-codec/issues/19-pldm-rbt-opaque-standard-messages.md
