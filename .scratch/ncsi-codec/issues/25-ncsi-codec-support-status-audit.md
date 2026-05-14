# NC-SI Codec Support Status Audit

Status: ready-for-agent
Category: documentation

## What to build

Add a separated `ncsi-codec` support-status audit to the **NC-SI Protocol Reference**. The audit should help maintainers see where protocol coverage, Python models, CLI encoding, decoding, tests, and known gaps diverge while keeping protocol facts separate from current implementation status.

## Acceptance criteria

- [ ] The reference contains a clearly separated support-status section that does not redefine protocol semantics.
- [ ] The audit uses evidence labels such as `Protocol covered`, `Modeled`, `CLI encode`, `Decode`, `Tests`, and `Gap`.
- [ ] The audit covers the **Complete Standard Control Command Set**, standard AEN handling, **OEM Envelope** handling, and PLDM-over-NC-SI-over-RBT **Opaque Standard Body** handling.
- [ ] The audit calls out known gaps discovered from the current codebase, including PLDM/RBT model coverage if it remains absent.
- [ ] The audit references stable public behavior rather than private helper names where possible.
- [ ] The document still reads as a protocol reference first, not an implementation status report.

## Blocked by

- .scratch/ncsi-codec/issues/22-complete-standard-command-set-reference-index.md
- .scratch/ncsi-codec/issues/23-aen-oem-and-opaque-standard-body-reference.md
