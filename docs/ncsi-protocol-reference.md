# NC-SI Protocol Reference

DMTF DSP0222 NC-SI 1.2.0 is the normative source for protocol semantics in this reference.

This is an original implementation-oriented reference for developers building or testing NC-SI Payload handling. It does not copy DSP0222 prose or tables verbatim. When this document is incomplete or ambiguous, use the Target Specification as the authority.

## Scope

The NC-SI Codec boundary is the NC-SI Payload. An Ethernet Frame may carry one NC-SI Payload with EtherType `0x88f8`, but Ethernet headers, VLAN tags, frame transmission, and packet capture formats are not part of the payload wire model.

Client/session/hardware transport behavior is out of scope. This reference does not define a transport client, raw socket behavior, package discovery session, command retry policy, Instance ID allocation policy, or hardware state machine.

## Terminology

Terms follow `CONTEXT.md` and the project ADRs:

- NC-SI Payload: the bytes interpreted by the codec after any explicit Ethernet Unwrap step.
- Ethernet Frame: the layer-2 container that may carry an NC-SI Payload.
- Control Command: a payload sent by a management controller to request a package or channel operation.
- Control Response: a payload sent by an NC-SI device in reply to a Control Command.
- Asynchronous Event Notification: a payload sent by an NC-SI device without a matching Control Command.
- Raw Body: uninterpreted bytes preserved for a supported payload kind whose body is not modeled.
- Opaque Standard Body: standards-defined nested protocol bytes preserved without parsing the nested protocol.
- Wire Checksum: the checksum value carried in the payload and validated against the wire bytes.

This reference keeps protocol facts separate from current NC-SI Codec support status. Later sections may describe the Complete Standard Control Command Set and standard Asynchronous Event Notification taxonomy without implying every field is currently modeled by the Python API or Codec CLI.

## Numeric Style

Hexadecimal is the primary notation for wire values. Decimal may be used for counts, lengths, and explanatory prose when that is clearer.

Multi-byte fields use network byte order. In field diagrams, byte offsets increase from left to right and then top to bottom.

ASCII byte-layout diagrams are the primary representation for message field layouts. They follow the 32-bit row style commonly used in RFCs, with bit positions shown above each row.

## Common Payload Layout

Every NC-SI Payload starts with a 16-octet common header, followed by a Payload Body, optional zero padding to align the Wire Checksum placement, and a 4-octet Wire Checksum.

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     MC ID     |      Rev      |    Reserved   |  Instance ID  |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|  Packet Type  |    Channel    |        Payload Length         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                           Reserved                            |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                           Reserved                            |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
~                         Payload Body                          ~
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                 0-3 octets of zero padding                    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         Wire Checksum                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

The common header fields are:

- `MC ID`: the management-controller identifier field. For standard payloads handled by this project, reserved header fields are expected to be `0x00` unless a later section states a specific non-zero meaning.
- `Rev`: the NC-SI header revision. The target revision used by this project is `0x01`.
- `Rsvd`: a reserved header octet.
- `IID`: Instance ID, supplied by the Control Command caller and echoed by matching Control Responses.
- `Type`: the packet type value identifying the Control Command, Control Response, or Asynchronous Event Notification.
- `Chan`: the package/channel address octet. The upper three bits carry Package and the lower five bits carry Channel.
- `Payload Length`: the length in octets of the Payload Body only. It does not include the 16-octet common header, checksum-alignment padding, or the Wire Checksum.
- `Reserved`: eight octets reserved in the common header.

## Payload Body

The Payload Body is interpreted according to the `Type` field and payload kind. A body can be empty, strongly modeled as command-specific fields, preserved as a Raw Body, or preserved as an Opaque Standard Body for standard nested protocol data.

The Payload Length field describes the body length before checksum-alignment padding. If the body length is not already aligned to the checksum boundary, zero padding appears after the Payload Body and before the Wire Checksum. The padding is not part of the Payload Body.

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
~                         Payload Body                          ~
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                 0-3 octets of zero padding                    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         Wire Checksum                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

## Wire Checksum Placement

The Wire Checksum is a 4-octet field placed after the common header, the Payload Body, and any alignment padding. It is not counted by Payload Length.

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
~                 Header and Payload Body bytes                 ~
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                 0-3 octets of zero padding                    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         Wire Checksum                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

The checksum covers the NC-SI Payload header and Payload Body bytes according to the Target Specification. Validation logic should treat an invalid Wire Checksum as a protocol issue rather than as an Ethernet framing issue.
