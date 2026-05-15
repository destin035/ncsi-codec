# NC-SI Codec

This context defines a reusable Python library and equivalent command-line interface for encoding and decoding NC-SI protocol frames.

## Language

**NC-SI Codec**:
A reusable Python library that converts between NC-SI protocol frames and structured Python values.
_Avoid_: standalone analyzer, packet generator, NC-SI client

**Codec CLI**:
A command-line interface that exposes the same encoding and decoding effects as the **NC-SI Codec**.
_Avoid_: partial CLI, demo CLI, transport client, JSON-only CLI

**Human-readable Decode Output**:
A command-line decode rendering optimized for a person inspecting NC-SI payload fields.
_Avoid_: lossy decode, table-only output

**JSON Decode Output**:
A command-line decode rendering that preserves the structured information returned by the **NC-SI Codec**.
_Avoid_: default decode output

**Command Encode Subcommand**:
A **Codec CLI** subcommand dedicated to encoding one strongly modeled **Control Command**.
_Avoid_: generic command type flag

**Response Encode Subcommand**:
A **Codec CLI** subcommand dedicated to encoding one strongly modeled **Control Response**.
_Avoid_: raw response shortcut

**Raw Encode Subcommand**:
A **Codec CLI** subcommand for encoding an explicitly unmodeled or malformed payload body.
_Avoid_: normal command subcommand

**Payload Input**:
A command-line source of NC-SI payload bytes such as a hex string, file, or standard input.
_Avoid_: packet capture input

**Target Specification**:
The DMTF DSP0222 NC-SI 1.2.0 protocol semantics used to interpret modeled fields.
_Avoid_: implementation version

**NC-SI Protocol Reference**:
A maintained implementation-oriented reference document that explains **Target Specification** protocol semantics for developers building or testing NC-SI payload handling.
_Avoid_: introductory tutorial, implementation status report, conformance matrix

**NC-SI Payload**:
The NC-SI protocol bytes carried after an Ethernet header with EtherType `0x88F8`.
_Avoid_: Ethernet frame, raw packet

**Payload Descriptor**:
A project-owned description of one **NC-SI Payload** shape, including its wire identity, modeled value, field layout, and presentation metadata.
_Avoid_: parser table, message registry, command schema

**Payload Field**:
A project-owned description of one field within a **Payload Descriptor** body layout, including its wire width, model mapping, validation behavior, command-line parameter behavior, and decode presentation defaults.
_Avoid_: field metadata, struct entry, CLI option

**Ordinary Modeled Payload**:
A strongly modeled **NC-SI Payload** whose body layout can be described as ordered **Payload Fields** without custom nested protocol, envelope, or multi-list parsing rules.
_Avoid_: simple payload, normal payload

**Ethernet Frame**:
A layer-2 frame that may carry exactly one **NC-SI Payload**.
_Avoid_: NC-SI payload

**Control Command**:
An NC-SI payload sent by a management controller to request a package or channel operation.
_Avoid_: request packet

**Control Response**:
An NC-SI payload sent by an NC-SI device in reply to a **Control Command**.
_Avoid_: response packet

**Asynchronous Event Notification**:
An NC-SI payload sent by an NC-SI device without a matching **Control Command** to report an event.
_Avoid_: AEN body, interrupt

**Raw Body**:
Uninterpreted bytes preserved for a supported payload kind whose body has not yet been modeled.
_Avoid_: unsupported payload

**Bring-up Command Set**:
The first-version set of strongly modeled NC-SI control commands needed for discovery, channel setup, link status, statistics, and AEN enablement.
_Avoid_: common commands, basic commands

**Complete Standard Control Command Set**:
The set of standard NC-SI control commands defined by the **Target Specification**, excluding vendor-specific **OEM Extension** bodies.
_Avoid_: all commands, every opcode

**Modeled AEN Set**:
The first-version set of strongly modeled asynchronous events: link status change, configuration required, and host network controller driver status change.
_Avoid_: all AENs

**OEM Extension**:
A vendor-specific NC-SI payload interpretation outside the **Target Specification** but still carried in NC-SI wire format.
_Avoid_: standard command, registered extension

**Opaque Standard Body**:
A standards-defined NC-SI command or response body whose nested protocol bytes are preserved without interpreting the nested protocol.
_Avoid_: unknown payload, vendor body

**OEM Envelope**:
The modeled vendor-identifying fields of an **OEM Extension**, such as an IANA enterprise number.
_Avoid_: raw OEM payload

**IANA Enterprise Number**:
A 24-bit vendor identifier carried in an **OEM Envelope**.
_Avoid_: vendor id, manufacturer id

**Response Result**:
The NC-SI response code and reason code that describe the outcome of a **Control Command**.
_Avoid_: status bytes, error tuple

**Command-specific Response Body**:
The response payload fields whose meaning depends on the matching **Control Command**.
_Avoid_: response blob

**Strict Decode**:
A decoding mode that rejects malformed NC-SI payloads instead of returning a partial interpretation.
_Avoid_: normal decode

**Lenient Decode**:
A decoding mode that preserves the best available interpretation of a malformed NC-SI payload together with validation diagnostics.
_Avoid_: permissive parse, sloppy decode

**Validation Diagnostic**:
A reported protocol issue such as an invalid checksum, inconsistent payload length, or illegal field value.
_Avoid_: warning, parse note

**Wire Checksum**:
The checksum value carried in an NC-SI payload and used to validate its wire representation.
_Avoid_: user checksum, hash

**Checksum Override**:
An explicit low-level choice to encode a non-derived **Wire Checksum** for test fixtures or malformed-payload reproduction.
_Avoid_: normal checksum input

**Package**:
An NC-SI device package addressable by a package identifier in the payload header.
_Avoid_: device, controller

**Channel**:
An NC-SI communication endpoint within a **Package** addressable by a channel identifier in the payload header.
_Avoid_: port, interface

**Instance ID**:
The NC-SI header value used by a management controller to correlate a **Control Response** with a **Control Command**.
_Avoid_: sequence number, transaction id

## Relationships

- The **NC-SI Codec** encodes and decodes **NC-SI Payloads**, not full **Ethernet Frames**.
- The **Codec CLI** provides command-line access to the same encoding and decoding behavior as the **NC-SI Codec**.
- The **Codec CLI** accepts **NC-SI Payloads**, not **Ethernet Frames**.
- The **Codec CLI** accepts parameterized subcommands as its primary input style.
- The **Codec CLI** uses **Human-readable Decode Output** by default and **JSON Decode Output** when explicitly requested.
- **Human-readable Decode Output** is complete rather than lossy: it includes decoded fields, raw wire values, checksum status, raw bodies, and validation diagnostics when present.
- Each strongly modeled **Control Command** has a **Command Encode Subcommand**.
- Each strongly modeled **Control Response** has a **Response Encode Subcommand**.
- A **Raw Encode Subcommand** is used when the caller needs an unmodeled command body or deliberate malformed payload.
- The **Codec CLI** decodes **Payload Input** from hex strings, files, or standard input.
- **Response Encode Subcommands** accept variable-length list fields as repeated options rather than comma-separated strings or raw body shortcuts.
- **Command Encode Subcommands** and **Response Encode Subcommands** expose compound wire fields as raw integer options unless a semantic value object already exists.
- Packet capture formats are outside the first-version **Codec CLI** scope.
- Ethernet wrapping and unwrapping are outside the **NC-SI Codec** and **Codec CLI** scope.
- Encoding produces an **NC-SI Payload**, not an **Ethernet Frame**.
- Removing **Ethernet Frame** support does not remove NC-SI VLAN control messages such as `Set VLAN Filter`, `Enable VLAN`, or `Disable VLAN`.
- The implementation interprets modeled fields according to the **Target Specification**.
- The **NC-SI Protocol Reference** explains **Target Specification** semantics for implementers without expanding the **NC-SI Codec** beyond payload encoding and decoding.
- The **NC-SI Protocol Reference** may mention **Ethernet Frames** as protocol background, but not as a supported project input, output, or helper capability.
- The **NC-SI Protocol Reference** is self-contained enough to include standard wire-structure diagrams, opcode tables, and field explanations while treating the **Target Specification** as the normative source.
- The **NC-SI Protocol Reference** uses ASCII byte-layout diagrams as the primary representation for message field layouts.
- The **NC-SI Protocol Reference** uses original field descriptions and organization rather than copying **Target Specification** prose or tables verbatim.
- The **NC-SI Protocol Reference** is organized by implementer reading path rather than by **Target Specification** chapter order or source-code module order.
- The **NC-SI Protocol Reference** cites the **Target Specification** at the top level rather than carrying per-section or per-table specification references.
- The **NC-SI Protocol Reference** covers the **Complete Standard Control Command Set** and all standard **Asynchronous Event Notification** semantics from the **Target Specification**, with **NC-SI Codec** support status separated from protocol facts.
- Each strongly modeled **NC-SI Payload** may have a **Payload Descriptor** used by both the **NC-SI Codec** and **Codec CLI** to keep protocol behavior and presentation metadata equivalent.
- A **Payload Descriptor** is made from **Payload Fields** so body encoding, body decoding, validation, command-line parameter behavior, **JSON Decode Output**, and **Human-readable Decode Output** derive from one field description when the payload has ordinary wire structure.
- An **Ordinary Modeled Payload** uses its **Payload Descriptor** as the source of truth for body encoding, body decoding, validation, command-line parameter behavior, **JSON Decode Output**, and **Human-readable Decode Output**.
- **OEM Extensions**, **Opaque Standard Bodies**, multi-list response bodies such as `Get Parameters`, and bodies with descriptor-inexpressible cross-field or bit-level reserved rules are not **Ordinary Modeled Payloads**.
- A decoded **NC-SI Payload** is a **Control Command**, **Control Response**, or **Asynchronous Event Notification**.
- A payload kind can be recognized even when its body is represented as a **Raw Body**.
- The **Bring-up Command Set** includes `Clear Initial State`, `Select Package`, `Deselect Package`, `Enable Channel`, `Disable Channel`, `Reset Channel`, `Get Version ID`, `Get Capabilities`, `Get Parameters`, `Get Controller Packet Statistics`, `Get NC-SI Statistics`, `Set Link`, `Get Link Status`, `Disable Channel Network TX`, `Enable Channel Network TX`, and `AEN Enable`.
- The next implementation target expands strong modeling from the **Bring-up Command Set** to the **Complete Standard Control Command Set**.
- The **Complete Standard Control Command Set** includes `Clear Initial State`, `Select Package`, `Deselect Package`, `Enable Channel`, `Disable Channel`, `Reset Channel`, `Enable Channel Network TX`, `Disable Channel Network TX`, `AEN Enable`, `Set Link`, `Get Link Status`, `Set VLAN Filter`, `Enable VLAN`, `Disable VLAN`, `Set MAC Address`, `Enable Broadcast Filtering`, `Disable Broadcast Filtering`, `Enable Global Multicast Filtering`, `Disable Global Multicast Filtering`, `Set NC-SI Flow Control`, `Get Version ID`, `Get Capabilities`, `Get Parameters`, `Get Controller Packet Statistics`, `Get NC-SI Statistics`, `Get NC-SI Pass-through Statistics`, `Get Package Status`, `Get Package UUID`, `OEM`, `PLDM Request over NC-SI over RBT`, `Get MC MAC Address`, `Query Pending NC PLDM Request`, and `Send NC PLDM Reply`.
- The **Complete Standard Control Command Set** includes PLDM-over-NC-SI-over-RBT standard opcodes from the **Target Specification**.
- PLDM-over-NC-SI-over-RBT payload data is modeled as an **Opaque Standard Body**, not parsed as PLDM protocol data.
- Each **Opaque Standard Body** still belongs to an independent standard **Control Command** or **Control Response** model rather than the unknown-payload fallback.
- **Opaque Standard Body** validation covers the NC-SI standard envelope length and reserved fields, but not nested protocol semantics such as PLDM contents.
- **Control Commands** outside the **Complete Standard Control Command Set** are decoded with a **Raw Body**.
- The **Modeled AEN Set** includes link status change, configuration required, and host network controller driver status change.
- AEN types outside the **Modeled AEN Set** are decoded with a **Raw Body** in the first version.
- An **OEM Extension** has an **OEM Envelope** and an uninterpreted **Raw Body** for OEM **Control Commands** and OEM **Control Responses**.
- OEM **Asynchronous Event Notifications** are not strongly modeled in the first version.
- An **OEM Envelope** contains an **IANA Enterprise Number**.
- First-version strong modeling covers both **Control Commands** and matching **Control Responses** for the **Bring-up Command Set**.
- A **Control Response** contains a **Response Result** and may contain a **Command-specific Response Body**.
- A `Get Parameters` **Control Response** contains zero or more MAC addresses and zero or more VLAN tags, with counts carried in the response body.
- Variable-length **Control Response** models preserve wire count fields and validate during encoding that each count matches the corresponding list length.
- A failed **Response Result** is decoded as protocol data and does not by itself remove the expected **Command-specific Response Body** shape.
- **Strict Decode** is the default decoding behavior for the **NC-SI Codec** and **Codec CLI**.
- **Lenient Decode** is explicit and returns **Validation Diagnostics** alongside any decoded structure.
- **Strict Decode** rejects malformed payloads but still returns a **Raw Body** for unknown payload types whose wire representation is valid.
- **Strict Decode** validates reserved fields for all strongly modeled standard messages.
- Normal encoding derives the **Wire Checksum** from the payload contents.
- Decoding preserves the observed **Wire Checksum** and whether it validated.
- **Checksum Override** is reserved for low-level use and is not part of ordinary strongly modeled encoding.
- A **Package** contains zero or more **Channels**.
- Most **Control Commands** target either a **Package** or a specific **Channel**.
- Package-level **Control Commands** still carry an explicit **Channel** identifier in public payload models; callers choose the wire identifier rather than the codec inferring package-level addressing.
- An **Instance ID** is supplied by the caller when encoding a **Control Command**.
- The **NC-SI Codec** does not allocate **Instance IDs** or manage command sessions.

## Example dialogue

> **Dev:** "Should this project send NC-SI traffic or parse whole Ethernet frames?"
> **Domain expert:** "No, protocol behavior belongs in the **NC-SI Codec** and applies to **NC-SI Payloads**. The **Codec CLI** exposes the same codec behavior from the command line, and unknown payload bodies should remain available as **Raw Body** bytes."

## Flagged ambiguities

- "frame" can mean either **Ethernet Frame** or **NC-SI Payload**; resolved: use the precise term instead of bare "frame".
- "VLAN" can mean an Ethernet 802.1Q frame tag or an NC-SI VLAN control message; resolved: Ethernet tagging is outside project scope, while NC-SI VLAN control messages remain in scope.
