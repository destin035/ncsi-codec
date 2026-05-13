# ncsi-codec

`ncsi-codec` is a Python 3.9, standard-library-only NC-SI Codec with a matching parameterized Codec CLI.

Only the Get Version ID tracer is implemented so far. The core API works with NC-SI Payload bytes, not Ethernet Frames or transport sessions.

## Python API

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

## Codec CLI

Encode a Get Version ID Control Command:

```sh
ncsi-codec encode get-version-id --package-id 1 --channel-id 2 --instance-id 42
```

The same CLI can run from the source tree before installation:

```sh
python -m ncsi_codec encode get-version-id --package-id 1 --channel-id 2 --instance-id 42
```

Decode an NC-SI Payload as human-readable output:

```sh
ncsi-codec decode --hex 0001002a152200000000000000000000ffffeab3
```

Decode the same NC-SI Payload as JSON Decode Output:

```sh
ncsi-codec decode --hex 0001002a152200000000000000000000ffffeab3 --json
```

The CLI calls the same NC-SI Codec API as Python callers.
