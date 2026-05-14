# PRD: NC-SI Codec

Status: ready-for-agent

## Revision History

- Issues 01-12 established the original Bring-up Command Set baseline for the NC-SI Codec.
- ADR 0002 expands the target from the Bring-up Command Set to the Complete Standard Control Command Set defined by DMTF DSP0222 NC-SI 1.2.0.
- Issues 13-20 implement the Complete Standard Control Command Set expansion while preserving the original payload-codec, CLI-equivalence, no-transport, and no-session boundaries.

## Problem Statement

Developers working with NC-SI need a Python 3.9, standard-library-only way to encode and decode NC-SI Payloads for pytest scenarios and command-line inspection. They need the same codec behavior available through both a reusable Python API and a parameterized Codec CLI, without taking on transport sessions, raw sockets, NIC access, external services, or third-party dependencies.

## Solution

Build an NC-SI Codec that converts between NC-SI Payload bytes and immutable structured Python values, plus a Codec CLI that exposes the same encoding and decoding effects from the command line. The original baseline models the Bring-up Command Set, matching Control Responses, the Modeled AEN Set, OEM Control Command/Control Response envelopes, checksum behavior, strict and lenient decoding, raw-body preservation, and explicit Ethernet Wrap/Ethernet Unwrap helpers.

The current target expands that baseline to the Complete Standard Control Command Set from DMTF DSP0222 NC-SI 1.2.0. Standard PLDM-over-NC-SI-over-RBT opcodes are modeled as independent NC-SI Control Commands and Control Responses, but nested PLDM payload bytes remain Opaque Standard Bodies rather than becoming a PLDM codec. Unknown future, vendor-specific, or otherwise unmodeled wire-valid payloads continue to use Raw Body fallback.

The implementation should be organized around deep modules with stable, testable interfaces: a protocol model layer, a payload codec layer, a checksum/validation layer, an Ethernet helper layer, CLI formatting and parsing adapters, and packaging/docs. The core codec remains responsible for NC-SI Payloads only; Ethernet frame handling is auxiliary and explicit.

## User Stories

1. As a pytest author, I want to encode an NC-SI Control Command from structured Python values, so that my tests can generate deterministic NC-SI Payload bytes.
2. As a pytest author, I want to decode an NC-SI Control Response into structured Python values, so that my tests can assert protocol fields without hand-parsing bytes.
3. As a pytest author, I want the library to work on Python 3.9 without third-party dependencies, so that it can run in restricted test environments.
4. As a pytest author, I want immutable payload models, so that decoded protocol values are safe to compare and cannot be accidentally mutated during assertions.
5. As a pytest author, I want stable exception types for decode, encode, and validation failures, so that tests can assert specific error categories.
6. As a pytest author, I want strict decoding by default, so that malformed payloads fail loudly during normal tests.
7. As a pytest author, I want lenient decoding as an explicit option, so that I can inspect malformed payloads while preserving diagnostics.
8. As a pytest author, I want lenient decoding to preserve trailing bytes, so that tests can inspect inputs with extra data.
9. As a pytest author, I want strict decoding to reject checksum mismatches, so that invalid wire representations are not accepted silently.
10. As a pytest author, I want strict decoding to reject length mismatches, so that corrupted payloads are detected.
11. As a pytest author, I want strict decoding to reject illegal reserved fields, so that the implementation follows the Target Specification.
12. As a pytest author, I want lenient decoding to return Validation Diagnostics for checksum, length, reserved-field, and illegal-value issues, so that malformed payloads can still be inspected.
13. As a pytest author, I want unknown but wire-valid Control Commands to decode with a Raw Body, so that vendor extensions and future opcodes remain inspectable.
14. As a pytest author, I want unknown but wire-valid Asynchronous Event Notifications to decode with a Raw Body, so that unmodeled events are not discarded.
15. As a pytest author, I want known payload types with invalid known-body lengths to fail in strict mode, so that corrupted known messages are not misclassified as raw extensions.
16. As a pytest author, I want Control Responses with failing Response Results to decode successfully, so that command failure is represented as protocol data rather than an exception.
17. As a pytest author, I want encode operations to compute the Wire Checksum automatically, so that normal tests cannot accidentally emit invalid checksums.
18. As a pytest author, I want an explicit Checksum Override path, so that negative tests can construct malformed payloads.
19. As a pytest author, I want Package, Channel, and Instance ID values to be represented explicitly, so that tests do not confuse protocol identifiers.
20. As a pytest author, I want Package and Channel identifiers to be range-checked in strong models, so that invalid normal payloads are rejected before encoding.
21. As a pytest author, I want Instance IDs supplied explicitly, so that the codec does not introduce hidden session state.
22. As a pytest author, I want the codec not to allocate Instance IDs, so that concurrent tests control request/response correlation themselves.
23. As a pytest author, I want the codec not to send traffic or manage sessions, so that tests remain pure and do not require root privileges or NIC access.
24. As a pytest author, I want to encode Control Responses, so that I can simulate NC-SI devices in tests.
25. As a pytest author, I want to encode Asynchronous Event Notifications, so that I can simulate event-producing NC-SI devices in tests.
26. As a pytest author, I want to decode Asynchronous Event Notifications, so that tests can assert event contents.
27. As a pytest author, I want bitfield raw values and interpreted flags, so that tests can assert both exact wire values and semantic meaning.
28. As a pytest author, I want unknown flag bits preserved, so that future or vendor-specific behavior is not lost.
29. As a pytest author, I want JSON-compatible decode representations available through the CLI, so that subprocess-based tests can assert CLI behavior precisely.
30. As a command-line user, I want a Codec CLI executable, so that I can inspect and generate NC-SI Payloads without writing Python code.
31. As a command-line user, I want parameterized Command Encode Subcommands, so that each strongly modeled Control Command has clear help and required options.
32. As a command-line user, I want a Raw Encode Subcommand, so that I can generate unmodeled or deliberately malformed payloads.
33. As a command-line user, I want encode output to default to normalized lowercase continuous hex, so that it is easy to copy into scripts and tests.
34. As a command-line user, I want a pretty hex output option, so that encoded bytes are easier to read manually.
35. As a command-line user, I want decode to accept hex input directly, so that I can inspect small payloads quickly.
36. As a command-line user, I want decode to accept payload input from a file, so that I can inspect exported payload bytes.
37. As a command-line user, I want decode to accept payload input from standard input, so that I can use shell pipelines.
38. As a command-line user, I want input format to distinguish raw bytes from hex text, so that files and stdin are interpreted unambiguously.
39. As a command-line user, I want decode to default to Human-readable Decode Output, so that I can inspect payloads without parsing JSON.
40. As a command-line user, I want Human-readable Decode Output to be complete rather than lossy, so that raw wire values, raw bodies, checksum state, and diagnostics are visible.
41. As a command-line user, I want JSON Decode Output on request, so that tools can consume a stable structured representation.
42. As a command-line user, I want all JSON bytes values represented as lowercase continuous hex strings, so that byte fields are consistent and easy to compare.
43. As a command-line user, I want successful CLI output on stdout and errors on stderr, so that shell scripts can compose commands reliably.
44. As a command-line user, I want argument errors to exit with the conventional argparse code, so that CLI misuse is easy to distinguish from protocol errors.
45. As a command-line user, I want protocol encode/decode failures to exit non-zero, so that CI jobs fail on invalid payloads.
46. As a command-line user, I want CLI subcommands and flags in kebab-case, so that command usage follows common shell conventions.
47. As a command-line user, I want the CLI available both as an installed console script and as a module entry point, so that it works before and after installation.
48. As a command-line user, I want explicit Ethernet Unwrap for untagged Ethernet Frames, so that I can decode NC-SI Payloads captured with Ethernet headers.
49. As a command-line user, I want explicit Ethernet Unwrap for single 802.1Q VLAN-tagged Ethernet Frames, so that common VLAN captures are supported.
50. As a command-line user, I want QinQ and multi-tag frames to fail clearly, so that unsupported Ethernet inputs are not misdecoded.
51. As a command-line user, I want Ethernet Unwrap to validate EtherType `0x88F8`, so that non-NC-SI Ethernet Frames are rejected.
52. As a command-line user, I want Ethernet Unwrap to ignore Ethernet padding based on the NC-SI payload length, so that minimum-frame padding does not break decode.
53. As a command-line user, I want direct payload decode to reject padding as trailing bytes in strict mode, so that the API boundary remains precise.
54. As a command-line user, I want explicit Ethernet Wrap, so that I can embed an encoded NC-SI Payload in an Ethernet Frame when needed.
55. As a command-line user, I want Ethernet Wrap to support untagged frames and single VLAN tags, so that generated test frames match common capture formats.
56. As a command-line user, I want MAC address CLI parameters in standard colon notation, so that Ethernet Wrap is familiar and unambiguous.
57. As a Python caller, I want Ethernet helper functions separate from the core payload codec, so that Ethernet handling is testable without changing the payload API.
58. As a Python caller, I want the core decode function to accept only NC-SI Payload bytes, so that it never guesses whether input is an Ethernet Frame.
59. As a Python caller, I want the core encode function to return NC-SI Payload bytes by default, so that transport concerns stay outside the codec.
60. As a Python caller, I want top-level encode and decode functions, so that the public API is small and stable.
61. As a Python caller, I want detailed models available from a model namespace, so that command-specific types are accessible without overcrowding the top-level API.
62. As a Python caller, I want the decode result to include the interpreted payload, Wire Checksum information, Validation Diagnostics, raw payload bytes, and trailing bytes, so that no input information is lost.
63. As a Python caller, I want the Target Specification to be DMTF DSP0222 NC-SI 1.2.0, so that modeled fields have a clear interpretation baseline.
64. As a Python caller, I want the codec to use network byte order internally without exposing endian configuration, so that callers cannot choose invalid wire encodings.
65. As a Python caller, I want integer wire values preserved separately from enum interpretation, so that unknown opcodes and future values remain representable.
66. As a Python caller, I want known constants represented with standard-library enum types where useful, so that code remains readable without third-party dependencies.
67. As a Python caller, I want stable raw integer values for command types, AEN types, response codes, reason codes, and flags, so that exact wire assertions are possible.
68. As a Python caller, I want known flag interpretations to use standard-library flag types where appropriate, so that bitfields are easier to read.
69. As a Python caller, I want the Complete Standard Control Command Set strongly modeled, so that every standard DSP0222 NC-SI 1.2.0 Control Command opcode has a structured API and decode path.
70. As a Python caller, I want matching Control Responses strongly modeled for the Complete Standard Control Command Set, so that responses are as useful as requests.
71. As a Python caller, I want Control Responses to include Response Results, so that response code and reason code are always visible.
72. As a Python caller, I want command/response matching represented by response model names and opcodes, so that the codec remains stateless while preserving protocol meaning.
73. As a Python caller, I want Link Status Change, Configuration Required, and Host Network Controller Driver Status Change AENs modeled, so that common event flows are easy to test.
74. As a Python caller, I want OEM Control Commands and OEM Control Responses to have an OEM Envelope, so that IANA Enterprise Numbers are structured parameters instead of opaque bytes.
75. As a Python caller, I want OEM vendor-specific payload bytes preserved as raw data, so that vendor details are not guessed or misrepresented.
76. As a Python caller, I want OEM AENs not to be strongly modeled in this product scope, so that the scope stays aligned to command/response OEM needs.
77. As a Python caller, I want IANA Enterprise Numbers range-checked as 24-bit values, so that invalid OEM envelopes cannot be emitted through normal models.
78. As a Python caller, I want IANA Enterprise Numbers displayed as decimal and fixed-width hex in CLI output, so that humans can inspect vendor identity accurately.
79. As a Python caller, I want no built-in vendor-name mapping for IANA Enterprise Numbers, so that the project does not maintain stale vendor metadata.
80. As a maintainer, I want a README with API and CLI examples, so that users can adopt the codec quickly.
81. As a maintainer, I want the public package import name to follow Python conventions, so that users can import the library naturally.
82. As a maintainer, I want the CLI executable name to match the project name, so that installation behavior is predictable.
83. As a maintainer, I want console-script packaging metadata, so that the CLI is installed by standard Python packaging tools.
84. As a maintainer, I want no registry mechanism for OEM extensions in this product scope, so that test isolation and API stability are preserved.
85. As a maintainer, I want no automatic encode-then-decode verification API, so that round-trip checks remain in the test suite rather than product surface area.
86. As a maintainer, I want no pcap parsing in this product scope, so that the project stays focused on payload and explicit Ethernet frame handling.
87. As a maintainer, I want no NC-SI client or session layer in this product scope, so that the codec does not own timeout, retry, network-interface, or state-machine behavior.
88. As a maintainer, I want tests based on static vectors and round trips, so that CI does not require hardware, root access, or network setup.
89. As a maintainer, I want protocol sample vectors derived from the Target Specification and later real captures added as fixtures, so that tests are grounded in documented wire behavior.
90. As a maintainer, I want CLI/API equivalence tests, so that the Codec CLI cannot drift from the NC-SI Codec behavior.
91. As a command-line user, I want parameterized Response Encode Subcommands for strongly modeled Control Responses, so that I can simulate NC-SI devices without raw response construction.
92. As a Python caller, I want standard PLDM-over-NC-SI-over-RBT opcodes represented as standard NC-SI messages, so that they are not confused with unknown Raw Body payloads.
93. As a Python caller, I want nested PLDM payload bytes preserved as Opaque Standard Bodies, so that the NC-SI Codec does not guess at PLDM semantics.
94. As a Python caller, I want variable-length response fields such as Get Parameters MAC/VLAN lists and Get MC MAC Address lists preserved completely, so that decoded protocol data is not truncated to one entry.
95. As a maintainer, I want the PRD to preserve issues 01-12 as the historical Bring-up baseline and issues 13-20 as the Complete Standard Control Command Set expansion, so that future work can understand the staged scope change.

## Implementation Decisions

- Build a reusable Python 3.9 NC-SI Codec and a parameterized Codec CLI with equivalent encoding and decoding effects.
- Use only the Python standard library; do not add runtime third-party dependencies.
- Treat the core codec boundary as NC-SI Payload bytes, not Ethernet Frames, packet captures, sockets, or sessions.
- Provide explicit Ethernet helper behavior for Ethernet Wrap and Ethernet Unwrap outside the core payload codec.
- Follow DMTF DSP0222 NC-SI 1.2.0 semantics for modeled fields.
- Use immutable dataclass-style public models for decoded and encodable values.
- Use a small public API with top-level encode and decode functions.
- Return a unified decoded result that carries the interpreted payload plus metadata such as raw bytes, Wire Checksum status, Validation Diagnostics, and trailing bytes.
- Preserve raw integer wire values for protocol constants and provide enum or flag interpretation as an additional layer.
- Use standard-library enum types for known command types, AEN types, response codes, reason codes, and stable flag groups where useful.
- Use ordinary integers and bytes in public models where they represent wire values; do not expose endian configuration.
- Model Package, Channel, Instance ID, and IANA Enterprise Number explicitly enough to prevent mixing protocol concepts.
- Range-check strong identifier models during normal construction and encoding.
- Require callers to supply Instance IDs; the codec must not allocate IDs or manage request/response sessions.
- Automatically derive Wire Checksum during normal encoding.
- Preserve the observed Wire Checksum during decoding.
- Reserve Checksum Override for explicit low-level or negative-test use.
- Make Strict Decode the default for both the API and Codec CLI.
- Make Lenient Decode explicit and attach Validation Diagnostics to malformed-but-inspectable payloads.
- In strict mode, reject malformed wire representations such as invalid checksums, inconsistent lengths, illegal reserved fields, invalid known-body lengths, and trailing bytes.
- In strict mode, return Raw Body for unknown but wire-valid payload types.
- In strict mode, validate reserved fields for all strongly modeled standard messages.
- In lenient mode, preserve best-effort decoded structure, raw bodies, trailing bytes, and diagnostics when enough header information exists.
- If an input is too truncated to identify the minimum payload structure, fail rather than returning an unparseable placeholder.
- Define a stable error hierarchy with a base codec error plus decode, encode, and validation failure categories.
- Preserve the Bring-up Command Set as the original issues 01-12 baseline: Clear Initial State, Select Package, Deselect Package, Enable Channel, Disable Channel, Reset Channel, Get Version ID, Get Capabilities, Get Parameters, Get Controller Packet Statistics, Get NC-SI Statistics, Set Link, Get Link Status, Disable Channel Network TX, Enable Channel Network TX, and AEN Enable.
- Expand strong modeling to the Complete Standard Control Command Set: Clear Initial State, Select Package, Deselect Package, Enable Channel, Disable Channel, Reset Channel, Enable Channel Network TX, Disable Channel Network TX, AEN Enable, Set Link, Get Link Status, Set VLAN Filter, Enable VLAN, Disable VLAN, Set MAC Address, Enable Broadcast Filtering, Disable Broadcast Filtering, Enable Global Multicast Filtering, Disable Global Multicast Filtering, Set NC-SI Flow Control, Get Version ID, Get Capabilities, Get Parameters, Get Controller Packet Statistics, Get NC-SI Statistics, Get NC-SI Pass-through Statistics, Get Package Status, Get Package UUID, OEM, PLDM Request over NC-SI over RBT, Get MC MAC Address, Query Pending NC PLDM Request, and Send NC PLDM Reply.
- Strongly model matching Control Responses for the Complete Standard Control Command Set, including Response Result and Command-specific Response Body where applicable.
- Model standard PLDM-over-NC-SI-over-RBT opcodes as independent standard NC-SI Control Commands and Control Responses.
- Preserve nested PLDM payload bytes as Opaque Standard Bodies and do not parse PLDM protocol semantics.
- Validate NC-SI standard envelope lengths and reserved fields for Opaque Standard Bodies while leaving nested protocol bytes uninterpreted.
- Correct Get Parameters Control Response modeling to support zero or more MAC addresses and zero or more VLAN tags, preserving wire count fields and validating count/list consistency during encoding.
- Model Get MC MAC Address Control Response as a variable-length response that preserves address count and all MAC address entries.
- Keep package-level Control Commands explicit about Package, Channel, and Instance ID values; the codec does not infer reserved-channel addressing.
- Treat a failing Response Result as a valid decoded Control Response rather than an exception.
- Strongly model the Modeled AEN Set: Link Status Change, Configuration Required, and Host Network Controller Driver Status Change.
- Decode AEN types outside the Modeled AEN Set as Raw Body in this product scope.
- Support encoding Control Commands, Control Responses, and Asynchronous Event Notifications.
- Model OEM Control Commands and OEM Control Responses with an OEM Envelope containing an IANA Enterprise Number.
- Treat bytes after the standard OEM Envelope as uninterpreted vendor-specific Raw Body.
- Do not strongly model OEM AENs in this product scope.
- Do not provide an OEM extension registry in this product scope.
- Do not include built-in IANA Enterprise Number to vendor-name mappings.
- For the Codec CLI, use parameterized subcommands rather than JSON-only input.
- Use one Command Encode Subcommand per strongly modeled Control Command.
- Use one Response Encode Subcommand per strongly modeled Control Response.
- Use repeated CLI options for variable-length list fields rather than comma-separated strings or raw body shortcuts.
- Expose compound wire fields as raw integer CLI options unless a semantic value object already exists.
- Provide Raw Encode Subcommands or equivalent explicit low-level subcommands for unmodeled and malformed payloads.
- Use kebab-case for CLI subcommands and options.
- Make CLI decode default to complete Human-readable Decode Output.
- Provide JSON Decode Output as an explicit CLI option.
- Represent bytes in JSON output as lowercase continuous hex strings.
- Show bitfield raw values, known flags, and unknown masks in decode output.
- Make CLI encode output default to lowercase continuous hex.
- Provide a pretty hex output option for human-readable encoded bytes.
- Accept flexible hex input that can tolerate common separators and prefixes, while normalizing output.
- Support CLI Payload Input from direct hex, files, and standard input.
- Distinguish file/stdin raw bytes from file/stdin hex text through explicit input format selection.
- Support explicit CLI Ethernet Unwrap for untagged Ethernet Frames and single 802.1Q VLAN-tagged Ethernet Frames.
- Reject QinQ and multi-tag Ethernet Frames in this product scope.
- Validate NC-SI EtherType during Ethernet Unwrap.
- Allow Ethernet Unwrap to ignore Ethernet padding based on the NC-SI payload length.
- Support explicit CLI Ethernet Wrap for untagged Ethernet Frames and single 802.1Q VLAN-tagged Ethernet Frames.
- Use colon-separated MAC address syntax in CLI parameters and human output.
- Keep Ethernet helper APIs testable without making Ethernet Frames part of the core payload codec.
- Install the CLI through console-script metadata and support a module entry point that calls the same CLI implementation.
- Use a package import name that follows Python conventions and a CLI executable name that follows the project name.
- Add README documentation covering installation/run modes, Python API examples, CLI examples, strict/lenient behavior, OEM envelope/raw body behavior, Ethernet Wrap/Ethernet Unwrap, and the no-third-party-dependencies constraint.
- Respect ADR 0001 for the project boundary, public interface strategy, OEM scope, and no-transport/no-session/no-registry decisions.
- Respect ADR 0002 for the Complete Standard Control Command Set expansion, PLDM/RBT opaque body boundary, and CLI/API equivalence for standard commands and responses.
- Deep module opportunity: the payload codec should expose a small encode/decode interface while encapsulating header parsing, body dispatch, length handling, checksum placement, raw-body fallback, and diagnostics.
- Deep module opportunity: the Ethernet helper should expose simple wrap/unwrap operations while encapsulating EtherType, VLAN, MAC, padding, and frame-shape details.
- Deep module opportunity: the CLI should be a thin adapter over the API and formatting layer, not a second protocol implementation.
- Deep module opportunity: the human and JSON renderers should consume decoded result objects and avoid duplicating decode logic.

## Testing Decisions

- Tests should exercise external behavior: encoded bytes, decoded model values, CLI stdout/stderr/exit codes, JSON shapes, and documented errors.
- Tests should not assert private helper call order, internal parser structure, or implementation-specific intermediate state.
- Use static protocol vectors and round-trip tests; do not require real NICs, root privileges, raw sockets, external services, or network downloads.
- Build protocol vectors from the Target Specification field definitions and annotate tests with the command or payload meaning they cover.
- Add real-device captures later only as supplemental fixtures, not as required infrastructure.
- Preserve regression coverage for every Bring-up Command Set Control Command encode/decode path from issues 01-12.
- Test the core payload codec for every Complete Standard Control Command Set Control Command encode/decode path.
- Test matching Control Response decode and encode behavior for the Complete Standard Control Command Set.
- Test Response Result handling, including failed response codes that must decode successfully.
- Test the Modeled AEN Set encode/decode behavior.
- Test unknown but wire-valid Control Commands, Control Responses, and AENs returning Raw Body.
- Test known payloads with invalid known-body lengths failing in strict mode and producing diagnostics in lenient mode.
- Test checksum calculation during encode and checksum validation during decode.
- Test Checksum Override for constructing malformed payloads.
- Test payload length mismatch, trailing bytes, reserved-field violations, illegal identifier ranges, and too-truncated inputs.
- Test bitfield outputs for raw values, known flags, and unknown masks.
- Test Package, Channel, Instance ID, and IANA Enterprise Number validation behavior.
- Test OEM Control Command and OEM Control Response envelope handling with raw vendor-specific payload bytes.
- Test that OEM vendor-specific bytes are not interpreted beyond the agreed envelope.
- Test PLDM-over-NC-SI-over-RBT standard messages as independent standard models with Opaque Standard Bodies.
- Test that nested PLDM payload bytes are preserved but not interpreted.
- Test variable-length Get Parameters and Get MC MAC Address responses, including zero-entry, one-entry, and multi-entry cases.
- Test count/list mismatch rejection during encoding for variable-length responses.
- Test strict and lenient decode behavior through both Python API and Codec CLI.
- Test CLI encode subcommands for each strongly modeled Control Command.
- Test CLI encode subcommands for each strongly modeled Control Response.
- Test CLI raw encode behavior for unmodeled or malformed payload construction.
- Test CLI decode human output for completeness, including checksum status, wire values, raw bodies, trailing bytes, and diagnostics.
- Test CLI JSON output for stable field names, lowercase continuous hex byte strings, flags, unknown masks, diagnostics, and raw bodies.
- Test CLI output normalization for encoded hex and pretty hex.
- Test CLI input parsing for direct hex, file bytes, file hex text, stdin bytes, and stdin hex text.
- Test CLI stdout/stderr and exit codes for success, argument errors, and protocol errors.
- Test Ethernet Unwrap for untagged NC-SI Ethernet Frames, single VLAN-tagged frames, non-NC-SI EtherTypes, too-short frames, padding, and unsupported multi-tag frames.
- Test Ethernet Wrap for untagged frames and single VLAN-tagged frames, including MAC address parsing and EtherType placement.
- Test that core encode/decode functions never require or infer Ethernet headers.
- Test CLI/API equivalence by comparing CLI outputs to API behavior for representative encode and decode cases.
- There is no existing codec test prior art in the repository; tests should establish the project conventions for protocol vector tests, CLI subprocess tests, and public API behavior tests.

## Out of Scope

- No NC-SI transport client, raw socket access, packet transmission, retry logic, timeout handling, or session state.
- No automatic Instance ID allocation.
- No package discovery state machine or channel state management.
- No pcap parsing in this product scope.
- No QinQ or multi-tag Ethernet frame support in this product scope.
- No automatic guessing that input bytes are an Ethernet Frame; Ethernet handling is explicit.
- No third-party runtime dependencies.
- No OEM extension registry or plugin system.
- No strong modeling of OEM vendor-specific bytes after the OEM Envelope.
- No strong modeling of OEM Asynchronous Event Notifications in this product scope.
- No built-in IANA Enterprise Number vendor-name database.
- No parsing of nested PLDM protocol semantics carried by standard PLDM-over-NC-SI-over-RBT messages.
- No strong modeling of future NC-SI commands outside the Target Specification.
- No JSON-only CLI input model as the primary interface.
- No lossy default decode output.
- No product API for encode-then-decode self-verification; round-trip verification belongs in tests.
- No direct support for packet capture file formats or live interface capture.
- No backward-compatibility commitments to Bring-up-only model shapes while the Complete Standard Control Command Set expansion is being implemented.

## Further Notes

- The project has a working issues 01-12 baseline implementation for the original Bring-up Command Set scope.
- ADR 0001 records the main boundary decision: payload codec first, equivalent CLI, explicit Ethernet helpers, standard-library-only Python 3.9, OEM envelope plus raw body, no transport/session layer, and no OEM registry.
- ADR 0002 records the Complete Standard Control Command Set expansion and the decision to keep PLDM/RBT nested payloads opaque.
- The glossary distinguishes NC-SI Payload from Ethernet Frame; implementation, docs, and CLI help should avoid ambiguous use of the word "frame" unless the precise term is obvious from context.
- Human-readable decode output must be complete, not merely a summary. JSON output exists for machine consumption, not as the only lossless representation.
- The CLI should call the same encode/decode API as Python callers to avoid protocol behavior drift.
