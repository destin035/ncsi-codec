import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import GetVersionIdCommand, GetVersionIdResponse, ResponseResult


class GetVersionIdTracerTests(unittest.TestCase):
    def test_get_version_id_command_encodes_and_decodes_through_public_api(self):
        command = GetVersionIdCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(
            encoded.hex(),
            "0001002a152200000000000000000000ffffeab3",
        )

        decoded = decode_payload(encoded)

        self.assertEqual(decoded.payload, command)
        self.assertEqual(decoded.raw, encoded)
        self.assertEqual(decoded.wire_checksum.value, 0xFFFFEAB3)
        self.assertTrue(decoded.wire_checksum.valid)
        self.assertEqual(decoded.diagnostics, ())
        self.assertEqual(decoded.trailing_bytes, b"")

    def test_get_version_id_response_encodes_and_decodes_through_public_api(self):
        response = GetVersionIdResponse(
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

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002a952200280000000000000000"
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef000000157fffcbcfc",
        )

        decoded = decode_payload(encoded)

        self.assertEqual(decoded.payload, response)
        self.assertEqual(decoded.raw, encoded)
        self.assertEqual(decoded.wire_checksum.value, 0xFFFCBCFC)
        self.assertTrue(decoded.wire_checksum.valid)


if __name__ == "__main__":
    unittest.main()
