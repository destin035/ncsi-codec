import subprocess
import sys
import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptor_for_model
from ncsi_codec.models import (
    ClearInitialStateCommand,
    DeselectPackageCommand,
    DisableChannelResponse,
    EnableChannelCommand,
    GetVersionIdCommand,
    GetVersionIdResponse,
    RawPayload,
    ResponseResult,
)


class PayloadDescriptorTests(unittest.TestCase):
    def test_lifecycle_empty_command_descriptors_own_empty_body_behavior(self):
        examples = (
            (ClearInitialStateCommand, "Clear Initial State", "clear-initial-state"),
            (DeselectPackageCommand, "Deselect Package", "deselect-package"),
            (EnableChannelCommand, "Enable Channel", "enable-channel"),
        )

        for model, name, cli_name in examples:
            with self.subTest(model=model.__name__):
                descriptor = descriptor_for_model(model)
                command = model(PackageId(1), ChannelId(2), InstanceId(42))

                self.assertEqual(descriptor.name, name)
                self.assertEqual(descriptor.cli_name, cli_name)
                self.assertEqual(descriptor.body_length, 0)
                self.assertEqual(descriptor.body_fields, ())
                self.assertEqual(descriptor.encode_parameters, ())
                self.assertEqual(descriptor.encode_body(command), b"")
                self.assertEqual(
                    descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b""),
                    command,
                )
                with self.assertRaises(ValidationError):
                    descriptor.decode_body(
                        command.package_id,
                        command.channel_id,
                        command.instance_id,
                        b"\x00",
                    )

    def test_simple_response_descriptors_own_response_result_body_behavior(self):
        descriptor = descriptor_for_model(DisableChannelResponse)
        response = DisableChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=1, reason=2),
        )

        self.assertEqual(descriptor.name, "Disable Channel")
        self.assertEqual(descriptor.cli_name, "disable-channel-response")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("response_code", 2, False), ("reason_code", 2, False)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--response-code", "--reason-code"),
        )
        self.assertEqual(descriptor.encode_body(response), b"\x00\x01\x00\x02")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x01\x00\x02"),
            response,
        )

        diagnostics = []
        self.assertEqual(
            descriptor.decode_body(
                response.package_id,
                response.channel_id,
                response.instance_id,
                b"\x00\x01\x00\x02\xff",
                strict=False,
                diagnostics=diagnostics,
            ),
            response,
        )
        self.assertEqual(diagnostics, ["invalid known body length"])

    def test_codecs_use_migrated_descriptor_lenient_body_diagnostics(self):
        malformed_command = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x00,
                name="Clear Initial State",
                raw_body=b"\xff",
            )
        )
        malformed_response = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x84,
                name="Disable Channel",
                response_result=ResponseResult(code=1, reason=2),
                raw_body=b"\xff",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_command)
        with self.assertRaises(ValidationError):
            decode_payload(malformed_response)

        decoded_command = decode_payload(malformed_command, strict=False)
        decoded_response = decode_payload(malformed_response, strict=False)

        self.assertIsInstance(decoded_command.payload, ClearInitialStateCommand)
        self.assertEqual(decoded_command.diagnostics, ("invalid known body length",))
        self.assertIsInstance(decoded_response.payload, DisableChannelResponse)
        self.assertEqual(decoded_response.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertEqual(decoded_response.diagnostics, ("invalid known body length",))

    def test_get_version_id_descriptors_expose_wire_body_and_cli_metadata(self):
        command = descriptor_for_model(GetVersionIdCommand)
        response = descriptor_for_model(GetVersionIdResponse)

        self.assertEqual(command.name, "Get Version ID")
        self.assertEqual(command.cli_name, "get-version-id")
        self.assertEqual(command.body_length, 0)
        self.assertEqual(command.body_fields, ())
        self.assertEqual(command.encode_parameters, ())

        self.assertEqual(response.name, "Get Version ID")
        self.assertEqual(response.cli_name, "get-version-id-response")
        self.assertEqual(response.body_length, 40)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in response.body_fields),
            (
                ("response_code", 2, False),
                ("reason_code", 2, False),
                ("major", 1, False),
                ("minor", 1, False),
                ("update", 1, False),
                ("alpha1", 1, False),
                ("reserved", 3, True),
                ("alpha2", 1, False),
                ("firmware_name", 12, False),
                ("firmware_version", 4, False),
                ("pci_vendor_id", 2, False),
                ("pci_device_id", 2, False),
                ("pci_subsystem_vendor_id", 2, False),
                ("pci_subsystem_id", 2, False),
                ("manufacturer_id", 4, False),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in response.encode_parameters),
            (
                "--response-code",
                "--reason-code",
                "--major",
                "--minor",
                "--update",
                "--alpha1",
                "--alpha2",
                "--firmware-name-hex",
                "--firmware-version",
                "--pci-vendor-id",
                "--pci-device-id",
                "--pci-subsystem-vendor-id",
                "--pci-subsystem-id",
                "--manufacturer-id",
            ),
        )

    def test_get_version_id_response_descriptor_owns_body_validation_and_round_trip(self):
        descriptor = descriptor_for_model(GetVersionIdResponse)
        response = _get_version_id_response()

        body = descriptor.encode_body(response)

        self.assertEqual(
            body.hex(),
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef000000157",
        )
        self.assertEqual(descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body), response)

        with self.assertRaises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body[:-4])
        with self.assertRaises(ValidationError):
            descriptor.decode_body(
                response.package_id,
                response.channel_id,
                response.instance_id,
                body[:8] + b"\x00\x00\x01" + body[11:],
            )

    def test_get_version_id_codecs_use_descriptor_body_behavior_at_public_entry_points(self):
        response = _get_version_id_response()
        malformed = bytearray(encode_payload(response))
        malformed[24:27] = b"\x00\x00\x01"
        malformed[-4:] = b"\xff\xfc\xbc\xfb"

        with self.assertRaises(ValidationError):
            decode_payload(bytes(malformed))

        decoded = decode_payload(bytes(malformed), strict=False)

        self.assertEqual(decoded.payload, response)
        self.assertEqual(decoded.diagnostics, ("invalid checksum", "reserved response fields"))

    def test_cli_uses_descriptor_metadata_for_get_version_id_response_encode_and_decode(self):
        encoded = _run_cli(
            "encode",
            "get-version-id-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "0",
            "--reason-code",
            "0",
            "--major",
            "1",
            "--minor",
            "2",
            "--update",
            "3",
            "--alpha1",
            "0",
            "--alpha2",
            "0",
            "--firmware-name-hex",
            "66772d312e30",
            "--firmware-version",
            "0x01020304",
            "--pci-vendor-id",
            "0x1234",
            "--pci-device-id",
            "0x5678",
            "--pci-subsystem-vendor-id",
            "0x9abc",
            "--pci-subsystem-id",
            "0xdef0",
            "--manufacturer-id",
            "0x000157",
        )

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(
            encoded.stdout.strip(),
            "0001002a952200280000000000000000"
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef000000157fffcbcfc",
        )

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"name": "Get Version ID"', decoded_json.stdout)
        self.assertIn('"firmware_name_hex": "66772d312e30"', decoded_json.stdout)

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Control Response: Get Version ID", decoded_human.stdout)
        self.assertIn("Firmware Name: fw-1.0", decoded_human.stdout)

def _get_version_id_response():
    return GetVersionIdResponse(
        package_id=PackageId(1),
        channel_id=ChannelId(2),
        instance_id=InstanceId(42),
        response_result=ResponseResult(code=0, reason=0),
        major=1,
        minor=2,
        update=3,
        alpha1=0,
        alpha2=0,
        firmware_name=b"fw-1.0",
        firmware_version=0x01020304,
        pci_vendor_id=0x1234,
        pci_device_id=0x5678,
        pci_subsystem_vendor_id=0x9ABC,
        pci_subsystem_id=0xDEF0,
        manufacturer_id=0x000157,
    )


def _run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ncsi_codec", *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


if __name__ == "__main__":
    unittest.main()
