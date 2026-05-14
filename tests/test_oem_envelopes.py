import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import IanaEnterpriseNumber, OemControlCommand, OemControlResponse, ResponseResult


class OemEnvelopeTests(unittest.TestCase):
    def test_oem_control_command_encodes_and_decodes_envelope(self):
        command = OemControlCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xde\xad\xbe\xef",
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a50220008000000000000000000112233deadbeeffffdefcb")
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, command)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_oem_control_response_encodes_and_decodes_envelope(self):
        response = OemControlResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=1, reason=2),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xca\xfe\xba\xbe",
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002ad022000c00000000000000000001000200112233cafebabefffd87a4")
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_iana_enterprise_number_is_24_bit(self):
        self.assertEqual(IanaEnterpriseNumber(0xFFFFFF).value, 0xFFFFFF)

        with self.assertRaises(ValueError):
            IanaEnterpriseNumber(-1)
        with self.assertRaises(ValueError):
            IanaEnterpriseNumber(0x1000000)


if __name__ == "__main__":
    unittest.main()
