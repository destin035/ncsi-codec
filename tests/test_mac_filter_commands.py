import unittest

from ncsi_codec import ChannelId, EncodeError, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import (
    DisableBroadcastFilteringCommand,
    DisableBroadcastFilteringResponse,
    DisableGlobalMulticastFilteringCommand,
    DisableGlobalMulticastFilteringResponse,
    EnableBroadcastFilteringCommand,
    EnableBroadcastFilteringResponse,
    EnableGlobalMulticastFilteringCommand,
    EnableGlobalMulticastFilteringResponse,
    RawPayload,
    ResponseResult,
    SetMacAddressCommand,
    SetMacAddressResponse,
)


class MacFilterCommandsTests(unittest.TestCase):
    def test_set_mac_address_command_encodes_and_decodes_wire_fields(self):
        command = SetMacAddressCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_address=b"\x0a\x0b\x0c\x0d\x0e\x0f",
            mac_address_index=5,
            address_type_and_operation=1,
        )

        encoded = encode_payload(command)

        self.assertEqual(
            encoded.hex(),
            "0001002a0e22000800000000000000000a0b0c0d0e0f0501ffffc883",
        )
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_set_mac_address_response_encodes_and_decodes_response_result(self):
        response = SetMacAddressResponse(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            ResponseResult(1, 2),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a8e220004000000000000000000010002ffff71ac")
        self.assertEqual(decode_payload(encoded).payload, response)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_filter_commands_encode_and_decode_through_public_api(self):
        examples = [
            (
                EnableBroadcastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=0x11223344),
                "0001002a10220004000000000000000011223344ffffab49",
            ),
            (
                DisableBroadcastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42)),
                "0001002a112200000000000000000000ffffeeb3",
            ),
            (
                EnableGlobalMulticastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=0x55667788),
                "0001002a12220004000000000000000055667788ffff20c1",
            ),
            (
                DisableGlobalMulticastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42)),
                "0001002a132200000000000000000000ffffecb3",
            ),
        ]

        for command, expected_hex in examples:
            with self.subTest(command=type(command).__name__):
                encoded = encode_payload(command)

                self.assertEqual(encoded.hex(), expected_hex)
                self.assertEqual(decode_payload(encoded).payload, command)
                self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_filter_responses_encode_and_decode_response_result(self):
        examples = [
            (
                EnableBroadcastFilteringResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a90220004000000000000000000010002ffff6fac",
            ),
            (
                DisableBroadcastFilteringResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a91220004000000000000000000010002ffff6eac",
            ),
            (
                EnableGlobalMulticastFilteringResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a92220004000000000000000000010002ffff6dac",
            ),
            (
                DisableGlobalMulticastFilteringResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
                "0001002a93220004000000000000000000010002ffff6cac",
            ),
        ]

        for response, expected_hex in examples:
            with self.subTest(response=type(response).__name__):
                encoded = encode_payload(response)

                self.assertEqual(encoded.hex(), expected_hex)
                self.assertEqual(decode_payload(encoded).payload, response)
                self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_set_mac_address_rejects_non_six_byte_mac_address(self):
        command = SetMacAddressCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_address=b"\x0a\x0b\x0c\x0d\x0e",
            mac_address_index=5,
            address_type_and_operation=1,
        )

        with self.assertRaises(EncodeError):
            encode_payload(command)

    def test_lenient_decode_preserves_filter_fields_with_invalid_body_length_diagnostic(self):
        malformed_command = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x10,
                name="Enable Broadcast Filtering",
                raw_body=b"\x11\x22\x33\x44\xff",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_command)

        decoded_command = decode_payload(malformed_command, strict=False)

        self.assertEqual(
            decoded_command.payload,
            EnableBroadcastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=0x11223344),
        )
        self.assertEqual(decoded_command.diagnostics, ("invalid known body length",))

        malformed_response = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x90,
                name="Enable Broadcast Filtering",
                raw_body=b"\xff",
                response_result=ResponseResult(1, 2),
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_response)

        decoded_response = decode_payload(malformed_response, strict=False)

        self.assertEqual(
            decoded_response.payload,
            EnableBroadcastFilteringResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
        )
        self.assertEqual(decoded_response.diagnostics, ("invalid known body length",))

    def test_lenient_decode_preserves_set_mac_address_fields_with_invalid_body_length_diagnostic(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x0E,
                name="Set MAC Address",
                raw_body=b"\x0a\x0b\x0c\x0d\x0e\x0f\x05\x01\xff",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        self.assertEqual(
            decoded.payload,
            SetMacAddressCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                mac_address=b"\x0a\x0b\x0c\x0d\x0e\x0f",
                mac_address_index=5,
                address_type_and_operation=1,
            ),
        )
        self.assertEqual(decoded.diagnostics, ("invalid known body length",))


if __name__ == "__main__":
    unittest.main()
