import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import (
    GetNcsiPassThroughStatisticsCommand,
    GetNcsiPassThroughStatisticsResponse,
    RawPayload,
    ResponseResult,
)


class PassThroughStatisticsTests(unittest.TestCase):
    def test_get_ncsi_pass_through_statistics_command_encodes_and_decodes(self):
        command = GetNcsiPassThroughStatisticsCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a1a2200000000000000000000ffffe5b3")
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_get_ncsi_pass_through_statistics_response_encodes_and_decodes_counters(self):
        response = GetNcsiPassThroughStatisticsResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            tx_packets=1,
            tx_dropped_packets=2,
            tx_channel_errors=3,
            tx_undersize_errors=4,
            rx_packets=5,
            rx_dropped_packets=6,
            rx_channel_errors=7,
            rx_undersize_errors=8,
            rx_oversize_errors=9,
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a9a2200280000000000000000"
            "0000000000000001000000020000000300000004"
            "0000000500000006000000070000000800000009ffff655e",
        )
        self.assertEqual(decode_payload(encoded).payload, response)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_pass_through_statistics_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex(
                "0001002a9a2200280000000000000000"
                "0001000200000000000000000000000000000000"
                "0000000000000000000000000000000000000000ffff6588"
            )
        )

        self.assertIsInstance(decoded.payload, GetNcsiPassThroughStatisticsResponse)
        self.assertEqual(decoded.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertTrue(decoded.wire_checksum.valid)

    def test_strict_decode_rejects_invalid_pass_through_statistics_response_length(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x9A,
                name="Get NC-SI Pass-through Statistics",
                raw_body=b"\x00" * 32,
                response_result=ResponseResult(code=0, reason=0),
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed)


if __name__ == "__main__":
    unittest.main()
