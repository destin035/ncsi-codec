# ncsi-codec

`ncsi-codec` is a Python 3.9, standard-library-only NC-SI Codec with an equivalent parameterized Codec CLI.

The core API encodes and decodes NC-SI Payload bytes. It has no transport client, no raw socket access, no packet capture parser, no session management, and no automatic Instance ID allocation.

The implementation targets the DMTF DSP0222 NC-SI 1.2.0 Target Specification. It models the Complete Standard Control Command Set as NC-SI Control Commands and matching Control Responses, with OEM Extension and PLDM-over-NC-SI-over-RBT boundaries documented below.

## Installation And Execution

Install the package with any PEP 517 compatible Python packaging tool. The package import name is `ncsi_codec`, and the console script is `ncsi-codec`.

The CLI can also run as a module entry point from a source checkout:

```sh
python -m ncsi_codec encode get-version-id --package-id 1 --channel-id 2 --instance-id 42
```

## Python API

Encode and decode an NC-SI Payload through the small top-level API:

```python
from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import GetVersionIdCommand

command = GetVersionIdCommand(
    package_id=PackageId(1),
    channel_id=ChannelId(2),
    instance_id=InstanceId(42),
)

payload = encode_payload(command)
decoded = decode_payload(payload)

assert decoded.payload == command
assert decoded.wire_checksum.valid
```

Detailed Control Command, Control Response, Asynchronous Event Notification, OEM, and raw-body models live in `ncsi_codec.models` so the top-level API stays small.

## Complete Standard Control Command Set

The NC-SI Codec models the Complete Standard Control Command Set defined by the Target Specification for NC-SI payload encoding and decoding. Each strongly modeled Control Command has a Command Encode Subcommand, and each strongly modeled Control Response has a Response Encode Subcommand.

Unknown future Control Commands, Control Responses, and Asynchronous Event Notifications remain wire-visible through Raw Body fallback when their NC-SI wire representation is valid. This keeps unknown payloads inspectable without treating them as supported standard message bodies.

## Opaque Standard Body

PLDM-over-NC-SI-over-RBT messages are standard NC-SI messages whose nested PLDM bytes are preserved as an Opaque Standard Body. Those bytes are not parsed as PLDM protocol semantics, and Opaque Standard Body is not Raw Body fallback.

```python
from ncsi_codec.models import PldmRequestOverNcsiOverRbtCommand

pldm = PldmRequestOverNcsiOverRbtCommand(
    package_id=PackageId(1),
    channel_id=ChannelId(2),
    instance_id=InstanceId(42),
    opaque_body=bytes.fromhex("80010203deadbe"),
)
```

```sh
ncsi-codec encode pldm-request-over-ncsi-over-rbt --package-id 1 --channel-id 2 --instance-id 42 --opaque-body 80010203deadbe
ncsi-codec encode query-pending-nc-pldm-request --package-id 1 --channel-id 2 --instance-id 42
```

## Codec CLI

The Codec CLI uses one parameterized Command Encode Subcommand per strongly modeled Control Command. Encode output defaults to lowercase continuous hex:

```sh
ncsi-codec encode get-version-id --package-id 1 --channel-id 2 --instance-id 42
```

Use `--pretty` on encode subcommands for byte-pair output:

```sh
ncsi-codec encode get-version-id --package-id 1 --channel-id 2 --instance-id 42 --pretty
```

Decode an NC-SI Payload as Human-readable Decode Output:

```sh
ncsi-codec decode --hex 0001002a152200000000000000000000ffffeab3
```

Decode the same NC-SI Payload as JSON Decode Output:

```sh
ncsi-codec decode --hex 0001002a152200000000000000000000ffffeab3 --json
```

The CLI can also read Payload Input from files or standard input. File and stdin input require `--input-format raw` or `--input-format hex` so raw bytes and hex text are unambiguous:

```sh
ncsi-codec decode --file payload.bin --input-format raw --json
ncsi-codec decode --stdin --input-format hex --json
```

The CLI calls the same NC-SI Codec API as Python callers.

## Decode Modes And Validation

Strict Decode is the default for both the Python API and Codec CLI. Strict Decode rejects malformed NC-SI Payload bytes such as invalid checksums, invalid known-body lengths, reserved-field violations, and trailing bytes.

Lenient Decode is explicit and keeps the best available decoded structure together with Validation Diagnostics:

```python
decoded = decode_payload(payload_bytes, strict=False)
assert decoded.diagnostics
```

```sh
ncsi-codec decode --hex 0001002a152200000000000000000000ffffeab3aabb --lenient
```

Unknown but wire-valid Control Commands, Control Responses, and Asynchronous Event Notifications decode with a Raw Body so future, vendor-specific, and currently unmodeled payloads remain inspectable.

Checksum Override is available for low-level fixtures and negative tests. Normal encoding derives the Wire Checksum automatically:

```python
payload = encode_payload(command, checksum_override=0x12345678)
```

## OEM Envelope

OEM Control Commands and OEM Control Responses use an OEM Envelope containing a 24-bit IANA Enterprise Number. The codec models that envelope and preserves raw vendor-specific payload bytes after it without a registry, plugin mechanism, or vendor-name mapping.

```python
from ncsi_codec.models import IanaEnterpriseNumber, OemControlCommand

oem = OemControlCommand(
    package_id=PackageId(1),
    channel_id=ChannelId(2),
    instance_id=InstanceId(42),
    iana_enterprise_number=IanaEnterpriseNumber(0x112233),
    raw_body=b"\xde\xad\xbe\xef",
)
```

## Ethernet Wrap And Ethernet Unwrap

Ethernet Wrap and Ethernet Unwrap are explicit helpers around the core NC-SI Payload codec. They support untagged Ethernet Frames and single 802.1Q VLAN tagged Ethernet Frames carrying EtherType `0x88f8`. QinQ and other multi-tag Ethernet Frames are out of scope and rejected clearly.

```python
from ncsi_codec import unwrap_ethernet_frame, wrap_ethernet_frame

frame = wrap_ethernet_frame(
    payload,
    destination_mac="aa:bb:cc:dd:ee:ff",
    source_mac="00:11:22:33:44:55",
)

unwrapped = unwrap_ethernet_frame(frame)
assert unwrapped.payload == payload
```

CLI Ethernet Wrap produces an Ethernet Frame as lowercase hex:

```sh
ncsi-codec ethernet-wrap --hex 0001002a152200000000000000000000ffffeab3 \
  --destination-mac aa:bb:cc:dd:ee:ff \
  --source-mac 00:11:22:33:44:55
```

CLI Ethernet Unwrap extracts the NC-SI Payload explicitly rather than auto-detecting Ethernet Frames during ordinary decode:

```sh
ncsi-codec ethernet-unwrap --hex aabbccddeeff00112233445588f80001002a152200000000000000000000ffffeab3
ncsi-codec ethernet-unwrap --hex aabbccddeeff00112233445588f80001002a152200000000000000000000ffffeab3 --decode --json
```

Use `--vlan-id` with Ethernet Wrap for a single 802.1Q VLAN tagged Ethernet Frame.
