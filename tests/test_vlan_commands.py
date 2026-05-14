import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import (
    DisableVlanCommand,
    DisableVlanResponse,
    EnableVlanCommand,
    EnableVlanResponse,
    RawPayload,
    ResponseResult,
    SetVlanFilterCommand,
    SetVlanFilterResponse,
)


class VlanCommandsTests(unittest.TestCase):
    def test_set_vlan_filter_command_encodes_and_decodes_filter_fields(self):
        command = SetVlanFilterCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            vlan_id=0x1234,
            filter_index=5,
            enable=1,
        )

        encoded = encode_payload(command)

        self.assertEqual(
            encoded.hex(),
            "0001002a0b22000800000000000000000000123400000501ffffdd76",
        )
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_enable_and_disable_vlan_commands_encode_and_decode_through_public_api(self):
        examples = [
            (
                EnableVlanCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3),
                "0001002a0c220004000000000000000000000003fffff3ac",
            ),
            (
                DisableVlanCommand(PackageId(1), ChannelId(2), InstanceId(42)),
                "0001002a0d2200000000000000000000fffff2b3",
            ),
        ]

        for command, expected_hex in examples:
            with self.subTest(command=type(command).__name__):
                encoded = encode_payload(command)

                self.assertEqual(encoded.hex(), expected_hex)
                self.assertEqual(decode_payload(encoded).payload, command)
                self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_vlan_responses_encode_and_decode_response_result(self):
        examples = [
            (
                SetVlanFilterResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a8b220004000000000000000000010002ffff74ac",
            ),
            (
                EnableVlanResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a8c220004000000000000000000010002ffff73ac",
            ),
            (
                DisableVlanResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a8d220004000000000000000000010002ffff72ac",
            ),
        ]

        for response, expected_hex in examples:
            with self.subTest(response=type(response).__name__):
                encoded = encode_payload(response)

                self.assertEqual(encoded.hex(), expected_hex)
                self.assertEqual(decode_payload(encoded).payload, response)
                self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_lenient_decode_preserves_set_vlan_filter_fields_with_reserved_field_diagnostic(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x0B,
                name="Set VLAN Filter",
                raw_body=b"\x00\x01\x12\x34\x00\x00\x05\x01",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        self.assertEqual(
            decoded.payload,
            SetVlanFilterCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                vlan_id=0x1234,
                filter_index=5,
                enable=1,
            ),
        )
        self.assertEqual(decoded.diagnostics, ("reserved command fields",))
        self.assertTrue(decoded.wire_checksum.valid)

    def test_lenient_decode_preserves_vlan_fields_with_invalid_body_length_diagnostic(self):
        malformed_command = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x0C,
                name="Enable VLAN",
                raw_body=b"\x00\x00\x00\x03\xff",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_command)

        decoded_command = decode_payload(malformed_command, strict=False)

        self.assertEqual(
            decoded_command.payload,
            EnableVlanCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3),
        )
        self.assertEqual(decoded_command.diagnostics, ("invalid known body length",))

        malformed_response = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x8C,
                name="Enable VLAN",
                raw_body=b"\xff",
                response_result=ResponseResult(1, 2),
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_response)

        decoded_response = decode_payload(malformed_response, strict=False)

        self.assertEqual(
            decoded_response.payload,
            EnableVlanResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
        )
        self.assertEqual(decoded_response.diagnostics, ("invalid known body length",))


if __name__ == "__main__":
    unittest.main()
