# AEN, OEM Envelope, and Opaque Standard Body Reference

Status: ready-for-human
Category: documentation

## What to build

Extend the **NC-SI Protocol Reference** with the non-command boundaries that implementers need to avoid misclassifying protocol data: standard **Asynchronous Event Notification** semantics, **OEM Envelope** handling, and PLDM-over-NC-SI-over-RBT **Opaque Standard Body** behavior.

## Acceptance criteria

- [x] The reference documents the standard AEN taxonomy from DSP0222 NC-SI 1.2.0 separately from the repository's current **Modeled AEN Set**.
- [x] AEN sections explain the shared AEN payload shape and reserve room for per-event ASCII field diagrams.
- [x] The OEM section documents the standard **OEM Envelope**, including the **IANA Enterprise Number**, while explicitly leaving vendor-specific bytes uninterpreted.
- [x] The PLDM-over-NC-SI-over-RBT section treats those messages as standard NC-SI messages and documents nested PLDM bytes as **Opaque Standard Body** data, not parsed PLDM semantics.
- [x] The section language follows `CONTEXT.md`, especially **Asynchronous Event Notification**, **OEM Extension**, **OEM Envelope**, **Raw Body**, and **Opaque Standard Body**.

## Blocked by

- .scratch/ncsi-codec/issues/21-ncsi-protocol-reference-shell-and-wire-model.md
