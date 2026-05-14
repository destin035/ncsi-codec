# Validation Guidance and Canonical Wire Examples

Status: ready-for-agent
Category: documentation

## What to build

Extend the **NC-SI Protocol Reference** with protocol-level validation guidance and a small set of canonical wire examples. The slice should help implementers and test authors understand checksum, length, reserved-field, strict decode, lenient decode, and representative encoded-byte behavior without turning the reference into an exhaustive fixture catalog.

## Acceptance criteria

- [ ] The reference explains checksum placement and calculation expectations at the NC-SI payload level.
- [ ] The reference explains payload length consistency, trailing bytes, reserved-field handling, and illegal-value validation as protocol-level concerns.
- [ ] The reference distinguishes **Strict Decode** and **Lenient Decode** expectations without making `ncsi-codec` exception classes the primary model.
- [ ] The reference includes canonical hex examples for one **Control Command**, one successful **Control Response**, one **Asynchronous Event Notification**, and one malformed or checksum-invalid payload.
- [ ] If an Ethernet-carried example is included, it clearly distinguishes **Ethernet Frame** wrapping from the core **NC-SI Payload**.
- [ ] Examples are described as illustrative protocol examples, not as exhaustive test-vector coverage for every command.

## Blocked by

- .scratch/ncsi-codec/issues/21-ncsi-protocol-reference-shell-and-wire-model.md
- .scratch/ncsi-codec/issues/22-complete-standard-command-set-reference-index.md
- .scratch/ncsi-codec/issues/23-aen-oem-and-opaque-standard-body-reference.md
