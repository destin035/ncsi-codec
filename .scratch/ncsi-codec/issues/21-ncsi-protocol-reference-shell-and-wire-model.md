# NC-SI Protocol Reference Shell and Common Wire Model

Status: ready-for-agent
Category: documentation

## What to build

Create the first vertical slice of the **NC-SI Protocol Reference** as an English, implementation-oriented document. The slice should establish the reference's source, style, protocol boundary, terminology, common NC-SI wire model, checksum placement, and ASCII byte-layout convention so later protocol sections have a stable structure to extend.

## Acceptance criteria

- [ ] `docs/ncsi-protocol-reference.md` exists and cites DMTF DSP0222 NC-SI 1.2.0 as the normative source at the top level.
- [ ] The document states that it is an original implementation-oriented reference and does not copy DSP0222 prose or tables verbatim.
- [ ] The document distinguishes **NC-SI Payload** from **Ethernet Frame** and keeps client/session/hardware transport behavior out of scope.
- [ ] The document defines the common NC-SI payload header, payload body, payload length, and checksum placement using ASCII byte-layout diagrams.
- [ ] The document states numeric style conventions: hexadecimal is primary for wire values and multi-byte fields use network byte order.
- [ ] The document terminology follows `CONTEXT.md` and does not contradict ADR 0001 or ADR 0002.

## Blocked by

None - can start immediately
