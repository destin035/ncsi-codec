import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import (
    GetControllerPacketStatisticsCommand,
    GetControllerPacketStatisticsResponse,
    GetNcsiStatisticsCommand,
    GetNcsiStatisticsResponse,
    ResponseResult,
)


class StatisticsCommandsTests(unittest.TestCase):
    def test_get_controller_packet_statistics_command_encodes_and_decodes(self):
        command = GetControllerPacketStatisticsCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a182200000000000000000000ffffe7b3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_get_controller_packet_statistics_response_encodes_and_decodes_counters(self):
        response = GetControllerPacketStatisticsResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            counter_cleared=1,
            rx_bytes=2,
            tx_bytes=3,
            rx_unicast_packets=4,
            rx_multicast_packets=5,
            rx_broadcast_packets=6,
            tx_unicast_packets=7,
            tx_multicast_packets=8,
            tx_broadcast_packets=9,
            fcs_errors=10,
            alignment_errors=11,
            false_carrier_detections=12,
            rx_runt_packets=13,
            rx_jabber_packets=14,
            rx_pause_xon_frames=15,
            rx_pause_xoff_frames=16,
            tx_pause_xon_frames=17,
            tx_pause_xoff_frames=18,
            tx_single_collision_frames=19,
            tx_multiple_collision_frames=20,
            tx_late_collision_frames=21,
            tx_excessive_collision_frames=22,
            rx_control_frames=23,
            rx_64_byte_frames=24,
            rx_65_to_127_byte_frames=25,
            rx_128_to_255_byte_frames=26,
            rx_256_to_511_byte_frames=27,
            rx_512_to_1023_byte_frames=28,
            rx_1024_to_1522_byte_frames=29,
            rx_1523_to_9022_byte_frames=30,
            tx_64_byte_frames=31,
            tx_65_to_127_byte_frames=32,
            tx_128_to_255_byte_frames=33,
            tx_256_to_511_byte_frames=34,
            tx_512_to_1023_byte_frames=35,
            tx_1024_to_1522_byte_frames=36,
            tx_1523_to_9022_byte_frames=37,
            rx_valid_bytes=38,
            rx_error_runt_packets=39,
            rx_error_jabber_packets=40,
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a982200cc0000000000000000"
            "0000000000000000000000010000000000000002"
            "000000000000000300000000000000040000000000000005"
            "000000000000000600000000000000070000000000000008"
            "00000000000000090000000a0000000b0000000c0000000d"
            "0000000e0000000f00000010000000110000001200000013"
            "000000140000001500000016000000170000001800000019"
            "0000001a0000001b0000001c0000001d0000001e0000001f"
            "000000200000002100000022000000230000002400000025"
            "00000000000000260000002700000028ffff63b3",
        )
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_get_ncsi_statistics_command_encodes_and_decodes(self):
        command = GetNcsiStatisticsCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a192200000000000000000000ffffe6b3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_get_ncsi_statistics_response_encodes_and_decodes_counters(self):
        response = GetNcsiStatisticsResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            rx_commands=1,
            dropped_commands=2,
            command_type_errors=3,
            command_checksum_errors=4,
            rx_packets=5,
            tx_packets=6,
            tx_aen_packets=7,
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a992200200000000000000000"
            "0000000000000001000000020000000300000004"
            "000000050000000600000007ffff6677",
        )
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_statistics_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex(
                "0001002a992200200000000000000000"
                "0001000200000000000000000000000000000000"
                "000000000000000000000000ffff6690"
            )
        )

        self.assertIsInstance(decoded.payload, GetNcsiStatisticsResponse)
        self.assertEqual(decoded.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertTrue(decoded.wire_checksum.valid)


if __name__ == "__main__":
    unittest.main()
