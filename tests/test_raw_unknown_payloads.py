import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import RawPayload, ResponseResult


class RawUnknownPayloadTests(unittest.TestCase):
    def test_raw_control_command_encodes_and_decodes_through_public_api(self):
        raw = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0x30,
            name="Unknown Control Command",
            raw_body=b"\xde\xad\xbe\xef",
        )

        encoded = encode_payload(raw)

        self.assertEqual(encoded.hex(), "0001002a302200040000000000000000deadbeeffffe3213")
        self.assertEqual(decode_payload(encoded).payload, raw)

    def test_raw_control_response_encodes_and_decodes_through_public_api(self):
        raw = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xB0,
            name="Unknown Control Response",
            raw_body=b"\xde\xad\xbe\xef",
            response_result=ResponseResult(code=1, reason=2),
        )

        encoded = encode_payload(raw)

        self.assertEqual(encoded.hex(), "0001002ab0220008000000000000000000010002deadbeeffffdb20c")
        self.assertEqual(decode_payload(encoded).payload, raw)

    def test_raw_aen_encodes_and_decodes_through_public_api(self):
        raw = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xFF,
            name="Unknown AEN",
            raw_body=b"\xaa\xbb\xcc\xdd",
            aen_type=0x99,
        )

        encoded = encode_payload(raw)

        self.assertEqual(encoded.hex(), "0001002aff220008000000000000000000000099aabbccddfffd887a")
        self.assertEqual(decode_payload(encoded).payload, raw)

    def test_unknown_control_command_decodes_as_raw_body_in_strict_mode(self):
        payload = bytes.fromhex("0001002a302200040000000000000000deadbeeffffe3213")

        decoded = decode_payload(payload)

        self.assertEqual(
            decoded.payload,
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x30,
                name="Unknown Control Command",
                raw_body=b"\xde\xad\xbe\xef",
            ),
        )
        self.assertTrue(decoded.wire_checksum.valid)
        self.assertEqual(decoded.diagnostics, ())
        self.assertEqual(decoded.payload.packet_type, 0x30)

    def test_unknown_control_response_decodes_result_and_raw_body_in_strict_mode(self):
        payload = bytes.fromhex("0001002ab0220008000000000000000000010002deadbeeffffdb20c")

        decoded = decode_payload(payload)

        self.assertEqual(
            decoded.payload,
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xB0,
                name="Unknown Control Response",
                raw_body=b"\xde\xad\xbe\xef",
                response_result=ResponseResult(code=1, reason=2),
            ),
        )
        self.assertTrue(decoded.wire_checksum.valid)

    def test_unknown_aen_decodes_type_and_raw_body_in_strict_mode(self):
        payload = bytes.fromhex("0001002aff220008000000000000000000000099aabbccddfffd887a")

        decoded = decode_payload(payload)

        self.assertEqual(
            decoded.payload,
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xFF,
                name="Unknown AEN",
                raw_body=b"\xaa\xbb\xcc\xdd",
                aen_type=0x99,
            ),
        )
        self.assertTrue(decoded.wire_checksum.valid)


if __name__ == "__main__":
    unittest.main()
