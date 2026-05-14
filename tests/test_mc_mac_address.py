import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.errors import ValidationError
from ncsi_codec.models import (
    GetMcMacAddressCommand,
    GetMcMacAddressResponse,
    RawPayload,
    ResponseResult,
)


class GetMcMacAddressTests(unittest.TestCase):
    def test_get_mc_mac_address_command_encodes_and_decodes(self):
        command = GetMcMacAddressCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a582200000000000000000000ffffa7b3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_get_mc_mac_address_response_preserves_multiple_addresses(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(
                b"\x0a\x0b\x0c\x0d\x0e\x0f",
                b"\x1a\x1b\x1c\x1d\x1e\x1f",
            ),
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002ad82200140000000000000000"
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21",
        )
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_get_mc_mac_address_response_preserves_zero_addresses(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002ad822000800000000000000000000000000000000ffff27ab")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_get_mc_mac_address_response_derives_count_from_addresses(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded[20], 1)
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_strict_decode_rejects_invalid_get_mc_mac_address_response_length(self):
        malformed = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xD8,
            name="Get MC MAC Address",
            raw_body=b"\x02\x00\x00\x00\x0a\x0b\x0c\x0d\x0e\x0f",
            response_result=ResponseResult(code=0, reason=0),
        )

        with self.assertRaises(ValidationError):
            decode_payload(encode_payload(malformed))

    def test_lenient_decode_reports_get_mc_mac_address_observed_count_mismatch(self):
        malformed = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xD8,
            name="Get MC MAC Address",
            raw_body=b"\x02\x00\x00\x00\x0a\x0b\x0c\x0d\x0e\x0f",
            response_result=ResponseResult(code=0, reason=0),
        )

        decoded = decode_payload(encode_payload(malformed), strict=False)

        self.assertIsInstance(decoded.payload, GetMcMacAddressResponse)
        self.assertEqual(decoded.diagnostics, ("list count fields do not match body length",))
        self.assertEqual(decoded.payload.mac_addresses, (b"\x0a\x0b\x0c\x0d\x0e\x0f",))


if __name__ == "__main__":
    unittest.main()
