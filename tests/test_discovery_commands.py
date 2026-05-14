import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import (
    GetCapabilitiesCommand,
    GetCapabilitiesResponse,
    GetParametersCommand,
    GetParametersResponse,
    RawPayload,
    ResponseResult,
)


class DiscoveryCommandsTests(unittest.TestCase):
    def test_get_capabilities_command_encodes_and_decodes_through_public_api(self):
        command = GetCapabilitiesCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a162200000000000000000000ffffe9b3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_get_capabilities_response_encodes_and_decodes_documented_fields(self):
        response = GetCapabilitiesResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            capabilities=0x00000083,
            broadcast_filter_capabilities=0x00000011,
            multicast_filter_capabilities=0x00000041,
            buffering_capabilities=0x00000100,
            aen_control_support=0x00000009,
            vlan_filter_count=4,
            mixed_filter_count=3,
            multicast_filter_count=2,
            unicast_filter_count=1,
            vlan_mode=5,
            channel_count=2,
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a962200200000000000000000"
            "000000000000008300000011000000410000010000000009"
            "0403020100000502ffff5caf",
        )
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_get_capabilities_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex(
                "0001002a962200200000000000000000"
                "000100020000000000000000000000000000000000000000"
                "0000000000000000ffff6990"
            )
        )

        self.assertIsInstance(decoded.payload, GetCapabilitiesResponse)
        self.assertEqual(decoded.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertTrue(decoded.wire_checksum.valid)

    def test_get_parameters_command_encodes_and_decodes_through_public_api(self):
        command = GetParametersCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a172200000000000000000000ffffe8b3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_get_parameters_response_encodes_and_decodes_documented_fields(self):
        response = GetParametersResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_address_enable_flags=0xA5,
            vlan_tag_enable_flags=0x0003,
            link_mode=0x00010001,
            broadcast_filter_mode=0x00010203,
            valid_modes=0x04000001,
            vlan_mode=5,
            flow_control_mode=6,
            aen_control_mode=0x00000009,
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
            vlan_tags=(0x1234,),
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a972200280000000000000000"
            "00000000010000a5010000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f1234ffff2472",
        )
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_get_parameters_response_preserves_multiple_mac_addresses_and_vlan_tags(self):
        response = GetParametersResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_address_enable_flags=0xA5,
            vlan_tag_enable_flags=0x0003,
            link_mode=0x00010001,
            broadcast_filter_mode=0x00010203,
            valid_modes=0x04000001,
            vlan_mode=5,
            flow_control_mode=6,
            aen_control_mode=0x00000009,
            mac_addresses=(
                b"\x0a\x0b\x0c\x0d\x0e\x0f",
                b"\x1a\x1b\x1c\x1d\x1e\x1f",
            ),
            vlan_tags=(0x1234, 0x5678),
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a972200300000000000000000"
            "00000000020000a5020000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f"
            "1a1b1c1d1e1f12345678fffe779b",
        )
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_get_parameters_response_preserves_empty_mac_address_and_vlan_tag_lists(self):
        response = GetParametersResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_address_enable_flags=0,
            vlan_tag_enable_flags=0,
            link_mode=0,
            broadcast_filter_mode=0,
            valid_modes=0,
            vlan_mode=0,
            flow_control_mode=0,
            aen_control_mode=0,
            mac_addresses=(),
            vlan_tags=(),
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a972200200000000000000000"
            "000000000000000000000000000000000000000000000000"
            "0000000000000000ffff6893",
        )
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_get_parameters_response_derives_counts_from_lists(self):
        response = GetParametersResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_address_enable_flags=0,
            vlan_tag_enable_flags=0,
            link_mode=0,
            broadcast_filter_mode=0,
            valid_modes=0,
            vlan_mode=0,
            flow_control_mode=0,
            aen_control_mode=0,
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
            vlan_tags=(0x1234,),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded[20], 1)
        self.assertEqual(encoded[24], 1)
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_get_parameters_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex(
                "0001002a972200200000000000000000"
                "00017fff0000000000000000000000000000000000000000"
                "0000000000000000fffee893"
            )
        )

        self.assertIsInstance(decoded.payload, GetParametersResponse)
        self.assertEqual(decoded.payload.response_result, ResponseResult(code=1, reason=0x7FFF))
        self.assertTrue(decoded.wire_checksum.valid)

    def test_lenient_decode_reports_get_parameters_observed_count_mismatch(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x97,
                name="Get Parameters",
                response_result=ResponseResult(code=0, reason=0),
                raw_body=bytes.fromhex(
                    "020000a5010000030001000100010203"
                    "0400000105060000000000090a0b0c0d0e0f1234"
                ),
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        self.assertIsInstance(decoded.payload, GetParametersResponse)
        self.assertEqual(decoded.diagnostics, ("list count fields do not match body length",))
        self.assertEqual(decoded.payload.mac_addresses, (b"\x0a\x0b\x0c\x0d\x0e\x0f",))
        self.assertEqual(decoded.payload.vlan_tags, ())


if __name__ == "__main__":
    unittest.main()
