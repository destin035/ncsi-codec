# NC-SI Protocol Reference

DMTF DSP0222 NC-SI 1.2.0 is the normative source for protocol semantics in this reference.

This is an original implementation-oriented reference for developers building or testing NC-SI Payload handling. It does not copy DSP0222 prose or tables verbatim. When this document is incomplete or ambiguous, use the Target Specification as the authority.

## Scope

The NC-SI Codec boundary is the NC-SI Payload. An Ethernet Frame may carry one NC-SI Payload with EtherType `0x88f8`, but Ethernet headers, VLAN tags, frame transmission, and packet capture formats are not part of the payload wire model.

Client/session/hardware transport behavior is out of scope. This reference does not define a transport client, raw socket behavior, package discovery session, command retry policy, Instance ID allocation policy, or hardware state machine.

## Terminology

Terms follow `CONTEXT.md` and the project ADRs:

- NC-SI Payload: the bytes interpreted by the codec after any caller-owned link-layer extraction.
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

## Complete Standard Control Command Set Opcode Index

The Complete Standard Control Command Set is indexed here as protocol data from the Target Specification. The response opcode for a standard Control Command is the command opcode with the response bit set, which is represented below as the corresponding hexadecimal response value.

This index is not an implementation-status table. It names protocol messages, opcode values, families, and concise behavior descriptions so later sections can add detailed field layouts without changing the command/response map.

| Family | Control Command | Command Opcode | Control Response Opcode | Description |
| --- | --- | --- | --- | --- |
| Lifecycle | `Clear Initial State` | `0x00` | `0x80` | Clears the initial-state condition for the addressed package or channel context. |
| Lifecycle | `Select Package` | `0x01` | `0x81` | Selects a package for management-controller ownership, including hardware arbitration control. |
| Lifecycle | `Deselect Package` | `0x02` | `0x82` | Releases a previously selected package from management-controller ownership. |
| Lifecycle | `Enable Channel` | `0x03` | `0x83` | Enables a channel so it can pass network traffic under NC-SI control. |
| Lifecycle | `Disable Channel` | `0x04` | `0x84` | Disables a channel, optionally allowing link-down behavior as directed by the command body. |
| Lifecycle | `Reset Channel` | `0x05` | `0x85` | Resets channel state while preserving the NC-SI payload boundary. |
| Network TX | `Enable Channel Network TX` | `0x06` | `0x86` | Allows host-bound network transmit traffic for the addressed channel. |
| Network TX | `Disable Channel Network TX` | `0x07` | `0x87` | Stops host-bound network transmit traffic for the addressed channel. |
| AEN Enablement | `AEN Enable` | `0x08` | `0x88` | Controls which Asynchronous Event Notification classes a device may emit. |
| Link | `Set Link` | `0x09` | `0x89` | Requests link-configuration behavior using standard and OEM link-mode fields. |
| Link | `Get Link Status` | `0x0A` | `0x8A` | Reports link state, additional link indications, and OEM link status data. |
| VLAN | `Set VLAN Filter` | `0x0B` | `0x8B` | Configures one VLAN filter table entry for the addressed channel. |
| VLAN | `Enable VLAN` | `0x0C` | `0x8C` | Enables VLAN filtering behavior according to the command mode field. |
| VLAN | `Disable VLAN` | `0x0D` | `0x8D` | Disables VLAN filtering behavior for the addressed channel. |
| MAC/Filtering | `Set MAC Address` | `0x0E` | `0x8E` | Programs one MAC address table entry and its address-type operation. |
| MAC/Filtering | `Enable Broadcast Filtering` | `0x10` | `0x90` | Enables selected broadcast packet filters. |
| MAC/Filtering | `Disable Broadcast Filtering` | `0x11` | `0x91` | Disables broadcast packet filtering behavior. |
| MAC/Filtering | `Enable Global Multicast Filtering` | `0x12` | `0x92` | Enables selected global multicast packet filters. |
| MAC/Filtering | `Disable Global Multicast Filtering` | `0x13` | `0x93` | Disables global multicast packet filtering behavior. |
| Flow Control | `Set NC-SI Flow Control` | `0x14` | `0x94` | Configures NC-SI flow-control behavior for the addressed channel. |
| Discovery and Parameters | `Get Version ID` | `0x15` | `0x95` | Reports NC-SI version, firmware identity, PCI identifiers, and manufacturer identity. |
| Discovery and Parameters | `Get Capabilities` | `0x16` | `0x96` | Reports channel capabilities, filtering capacities, and supported AEN classes. |
| Discovery and Parameters | `Get Parameters` | `0x17` | `0x97` | Reports current channel parameters, enabled filters, link modes, MAC addresses, and VLAN tags. |
| Statistics | `Get Controller Packet Statistics` | `0x18` | `0x98` | Reports management-controller packet counters and related receive/transmit error counters. |
| Statistics | `Get NC-SI Statistics` | `0x19` | `0x99` | Reports NC-SI command, packet, AEN, and command-error counters. |
| Statistics | `Get NC-SI Pass-through Statistics` | `0x1A` | `0x9A` | Reports pass-through transmit and receive packet counters and error counters. |
| Package Information | `Get Package Status` | `0x1B` | `0x9B` | Reports package-level hardware arbitration and package status data. |
| OEM | `OEM` | `0x50` | `0xD0` | Carries an OEM Envelope and vendor-specific payload bytes outside standard body semantics. |
| PLDM-over-NC-SI-over-RBT | `PLDM Request over NC-SI over RBT` | `0x51` | `0xD1` | Carries an NC-SI standard envelope for a nested PLDM request over RBT as opaque standard data. |
| Package Information | `Get Package UUID` | `0x52` | `0xD2` | Reports the package UUID value. |
| PLDM-over-NC-SI-over-RBT | `Query Pending NC PLDM Request` | `0x56` | `0xD6` | Queries whether an NC-originated PLDM request is pending. |
| PLDM-over-NC-SI-over-RBT | `Send NC PLDM Reply` | `0x57` | `0xD7` | Carries a reply for an NC-originated PLDM request as opaque standard data. |
| MC MAC Address | `Get MC MAC Address` | `0x58` | `0xD8` | Reports one or more management-controller MAC addresses. |

## Command Family Field Layout Placeholders

The field-layout subsections below are placeholders to be filled incrementally from the Target Specification. Each completed field layout must use ASCII byte-layout diagrams and keep protocol facts separate from repository support status.

### Lifecycle Messages

Field layouts for package and channel lifecycle commands and responses are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Network TX Messages

Field layouts for channel network transmit enablement commands and responses are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### AEN Enablement Messages

Field layouts for Asynchronous Event Notification enablement commands and responses are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Link Messages

Field layouts for link configuration and link-status messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### VLAN Messages

Field layouts for VLAN filter and VLAN enablement messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### MAC/Filtering Messages

Field layouts for MAC address programming, broadcast filtering, and global multicast filtering messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Flow Control Messages

Field layouts for NC-SI flow-control messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Discovery and Parameters Messages

Field layouts for version, capability, and parameter discovery messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Statistics Messages

Field layouts for controller packet, NC-SI, and pass-through statistics messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### Package Information Messages

Field layouts for package status and package UUID messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### OEM Messages

Field layouts for the OEM Envelope and OEM command/response bodies are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

### PLDM-over-NC-SI-over-RBT Messages

Field layouts for PLDM-over-NC-SI-over-RBT standard envelopes are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams. Nested PLDM bytes remain opaque standard data for this reference.

### MC MAC Address Messages

Field layouts for management-controller MAC address messages are to be filled incrementally from the Target Specification and must use ASCII byte-layout diagrams.

## Asynchronous Event Notification Reference

An Asynchronous Event Notification is an NC-SI Payload sent by an NC-SI device without a matching Control Command. AEN payloads use packet type `0xFF` in the common NC-SI header and carry an AEN Type inside the Payload Body.

The table below is the standard AEN taxonomy from the Target Specification, separate from the repository's current Modeled AEN Set. The taxonomy is protocol fact; the Modeled AEN Set is an implementation-support concept used elsewhere in this repository.

| AEN Type | Asynchronous Event Notification | Description |
| --- | --- | --- |
| `0x00` | `Link Status Change` | Reports a link-state change and related link-status information for a channel. |
| `0x01` | `Configuration Required` | Reports that the management controller should perform or refresh channel configuration. |
| `0x02` | `Host Network Controller Driver Status Change` | Reports a change in host network controller driver readiness. |

The shared AEN payload shape starts with three reserved octets and one AEN Type octet, followed by event-specific fields. The Payload Length includes the reserved octets, AEN Type, and event-specific fields; it does not include checksum-alignment padding or the Wire Checksum.

```text
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|     NC-SI common header with Packet Type 0xFF                 |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                    Reserved                   |   AEN Type    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                                                               |
~                    Event-specific fields                      ~
|                                                               |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                 0-3 octets of zero padding                    |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         Wire Checksum                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

AEN field layouts are reserved for incremental completion. Per-event ASCII field diagrams should be added under this section as each event body is described in detail.

## OEM Extension and OEM Envelope

An OEM Extension is a vendor-specific NC-SI payload interpretation outside the Target Specification's standard command-specific bodies, but still carried in NC-SI wire format. The standard `OEM` Control Command and Control Response opcodes identify an OEM Envelope before any vendor-specific bytes.

The OEM Envelope carries an IANA Enterprise Number. In this project language, the IANA Enterprise Number is a 24-bit vendor identifier; when represented in the standard OEM envelope field, the remaining high-order octet is reserved by the envelope format.

Bytes after the OEM Envelope belong to the OEM Extension. Those vendor-specific bytes remain uninterpreted by this reference. In domain terms, they are preserved as Raw Body data rather than being treated as standard command-specific fields.

## Opaque Standard Body Messages

PLDM-over-NC-SI-over-RBT messages are standard NC-SI messages, not OEM Extension messages and not unknown payloads. The standard message identities in this family are `PLDM Request over NC-SI over RBT`, `Query Pending NC PLDM Request`, and `Send NC PLDM Reply`.

The nested PLDM bytes carried by those messages are Opaque Standard Body data. They remain part of a recognized standard Control Command or Control Response, but nested PLDM bytes are not parsed as PLDM protocol semantics.

Opaque Standard Body is not Raw Body fallback. Raw Body is for uninterpreted bytes in unknown, future, malformed, or explicitly unmodeled payload bodies; Opaque Standard Body is for standards-defined NC-SI bodies whose nested protocol data is deliberately preserved without becoming a PLDM codec.

## Protocol Validation Guidance

This section gives checksum placement and calculation expectations, length checks, and decode-mode expectations at the NC-SI Payload level. These are protocol-level concerns for implementers and test authors, not transport-session behavior.

The Wire Checksum is placed after the NC-SI common header, the Payload Body, and any checksum-alignment padding. The checksum is calculated over the NC-SI common header and Payload Body bytes, not over an Ethernet Frame, Ethernet header, VLAN tag, packet capture record, trailing bytes outside the payload, or the checksum field itself.

Payload Length must be consistent with the bytes present in the NC-SI Payload. It describes only the Payload Body. It excludes the 16-octet common header, checksum-alignment padding, the Wire Checksum, and any trailing bytes. If Payload Length points beyond the available bytes, the payload is malformed. If extra bytes appear after the expected Wire Checksum, those bytes are trailing bytes and should be reported as a protocol issue rather than silently treated as part of the Payload Body.

The reserved-field handling rule is also a protocol-level validation concern. Reserved fields in the common header, AEN header, and command-specific or response-specific bodies should carry the value required by the Target Specification. Non-zero reserved bits or octets are validation issues unless a later standard section gives them meaning.

The illegal-value validation rule covers recognized fields whose raw values fall outside the range or value set allowed by the Target Specification. Examples include unsupported packet revisions, body lengths that are invalid for a known message, list-count fields that do not match variable-length body data, and enum-like fields with values that are not legal for that field.

Strict Decode rejects malformed NC-SI Payload bytes instead of returning a partial interpretation. Lenient Decode preserves the best available decoded structure when enough wire data remains meaningful and reports each Validation Diagnostic, such as invalid checksum, trailing bytes, reserved fields, or invalid known body length. Both modes are protocol policies; exception class names are not the primary model in this reference.

## Canonical Wire Examples

These are illustrative protocol examples, not exhaustive test-vector coverage for every command. They are intentionally small and stable so implementers can check byte ordering, Payload Length, Wire Checksum placement, and decode-mode behavior.

### Control Command: Get Version ID

NC-SI Payload example:

```hex
0001002a152200000000000000000000ffffeab3
```

This Control Command has Packet Type `0x15`, Package `0x1`, Channel `0x02`, Instance ID `0x2A`, an empty Payload Body, and Wire Checksum `0xffffeab3`.

### Control Response: Get Version ID Response

NC-SI Payload example:

```hex
0001002a95220028000000000000000000000000010203000000000066772d312e3000000000000001020304123456789abcdef000000157fffcbcfc
```

This successful Control Response has Packet Type `0x95`, Response Result `0x0000/0x0000`, Payload Length `0x0028`, version and firmware-identification fields, and Wire Checksum `0xfffcbcfc`.

### Asynchronous Event Notification: Configuration Required

NC-SI Payload example:

```hex
0001002aff220004000000000000000000000001ffff00ae
```

This Asynchronous Event Notification has Packet Type `0xFF`, AEN Type `0x01`, no event-specific fields beyond the shared AEN header, and Wire Checksum `0xffff00ae`.

### Malformed: Invalid checksum

NC-SI Payload example:

```hex
0001002a152200000000000000000000ffffea00
```

This payload is the Get Version ID Control Command shape with the observed Wire Checksum changed to `0xffffea00`. Strict Decode should reject it. Lenient Decode may preserve the command interpretation and report a Validation Diagnostic for the invalid checksum, with the calculated checksum remaining `0xffffeab3`.

## ncsi-codec Support Status Audit

This support-status audit is separated from the protocol reference sections above. It does not redefine protocol semantics; it records current `ncsi-codec` evidence so maintainers can see where protocol coverage, public Python models, parameterized Codec CLI encode subcommands, public decode behavior, tests, and gaps diverge. The document still reads as a protocol reference first, with this audit as a maintenance appendix.

| Area | Protocol covered | Modeled | CLI encode | Decode | Tests | Gap |
| --- | --- | --- | --- | --- | --- | --- |
| Complete Standard Control Command Set | Opcode index and family placeholders cover the standard command/response map. | Public Python models cover the Bring-up Command Set plus VLAN, MAC/filtering, flow control, pass-through statistics, package status, package UUID, MC MAC address, OEM Envelope messages, and PLDM/RBT Opaque Standard Body messages. | Parameterized Codec CLI encode subcommands cover modeled commands and responses; raw encode paths are available for explicitly unmodeled payload bodies. | Public decode behavior recognizes modeled standard commands and responses, preserves unknown wire-valid payloads as Raw Body, and reports Validation Diagnostics in Lenient Decode. | Regression tests cover public API round trips, CLI encoding/decoding, raw fallback, validation behavior, and protocol reference documentation. | Transport-specific AEN enablement and SPDM-over-NC-SI-over-RBT opcodes remain future audit gaps. |
| Standard AEN handling | Standard AEN taxonomy documents Link Status Change, Configuration Required, and Host Network Controller Driver Status Change. | Public Python models cover the current Modeled AEN Set for those standard AENs. | Parameterized Codec CLI encode subcommands cover the modeled AEN payloads, and raw encode paths are available for other AEN payloads. | Public decode behavior identifies modeled AENs and preserves unmodeled AEN types as Raw Body when wire-valid. | Regression tests cover modeled AEN API/CLI round trips, raw fallback, and bitfield preservation. | OEM Asynchronous Event Notifications and future AEN types are not strongly modeled. |
| OEM Envelope handling | OEM Extension and OEM Envelope sections document the standard envelope and IANA Enterprise Number boundary. | Public Python models represent OEM Control Command and Control Response envelopes while leaving vendor-specific bytes uninterpreted. | Parameterized Codec CLI encode subcommands cover OEM command and response envelopes with body bytes supplied as input. | Public decode behavior extracts the OEM Envelope and preserves vendor-specific bytes as Raw Body. | Regression tests cover OEM command/response envelope round trips and IANA Enterprise Number bounds. | Vendor-specific registry parsing is intentionally absent. |
| PLDM-over-NC-SI-over-RBT Opaque Standard Body handling | The command index and Opaque Standard Body section identify PLDM/RBT messages as standard NC-SI messages. | Public Python models represent PLDM Request over NC-SI over RBT, Query Pending NC PLDM Request, and Send NC PLDM Reply commands and responses while preserving nested PLDM bytes as Opaque Standard Body data. | Parameterized Codec CLI encode subcommands cover each modeled PLDM/RBT command and response, with opaque body bytes supplied as hex where applicable. | Public decode behavior identifies PLDM/RBT opcodes as independent standard messages and distinguishes Opaque Standard Body from Raw Body fallback. | Regression tests cover PLDM/RBT API round trips, CLI encoding/decoding, lenient decoding, reserved-field validation, and raw-fallback regression behavior. | Nested PLDM protocol semantics are intentionally not parsed. |
