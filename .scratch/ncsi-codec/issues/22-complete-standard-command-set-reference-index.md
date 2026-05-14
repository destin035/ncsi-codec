# Complete Standard Control Command Set Reference Index

Status: ready-for-agent
Category: documentation

## What to build

Extend the **NC-SI Protocol Reference** with a self-contained index of the **Complete Standard Control Command Set** from the **Target Specification**. The index should give implementers a complete command/response map and establish per-command-family placeholders for future exhaustive ASCII field diagrams without mixing protocol facts with current implementation status.

## Acceptance criteria

- [ ] The reference contains an opcode index for every standard DSP0222 NC-SI 1.2.0 **Control Command** and matching **Control Response** in the **Complete Standard Control Command Set**.
- [ ] The index includes command names, command opcodes, response opcodes, message family/grouping, and concise original descriptions.
- [ ] The reference includes per-family sections or placeholders for lifecycle, network TX, AEN enablement, link, VLAN, MAC/filtering, statistics, package information, OEM, PLDM-over-NC-SI-over-RBT, and MC MAC address messages.
- [ ] Field-layout placeholders clearly say they are to be filled incrementally from the **Target Specification** and must use ASCII byte-layout diagrams.
- [ ] Protocol facts are not represented as `ncsi-codec` implementation status in this slice.

## Blocked by

- .scratch/ncsi-codec/issues/21-ncsi-protocol-reference-shell-and-wire-model.md
