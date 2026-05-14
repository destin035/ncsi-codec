import unittest

from ncsi_codec import ChannelId, EncodeError, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import (
    GetPackageStatusCommand,
    GetPackageStatusResponse,
    GetPackageUuidCommand,
    GetPackageUuidResponse,
    RawPayload,
    ResponseResult,
)


class PackageMessagesTests(unittest.TestCase):
    def test_get_package_status_command_encodes_and_decodes(self):
        command = GetPackageStatusCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a1b2200000000000000000000ffffe4b3")
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_get_package_status_response_encodes_and_decodes_hardware_arbitration_status(self):
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            hardware_arbitration_status=0x11223344,
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a9b22000800000000000000000000000011223344ffff2045")
        self.assertEqual(decode_payload(encoded).payload, response)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_get_package_uuid_command_encodes_and_decodes(self):
        command = GetPackageUuidCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a522200000000000000000000ffffadb3")
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_get_package_uuid_response_encodes_and_decodes_raw_uuid_bytes(self):
        response = GetPackageUuidResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            uuid=b"\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\xcc\xdd\xee\xff",
        )

        encoded = encode_payload(response)

        self.assertEqual(
            encoded.hex(),
            "0001002ad22200140000000000000000"
            "0000000000112233445566778899aabbccddeefffffb715f",
        )
        self.assertEqual(decode_payload(encoded).payload, response)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_strict_decode_rejects_invalid_package_message_response_lengths(self):
        examples = [
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x9B,
                name="Get Package Status",
                raw_body=b"\x11\x22\x33",
                response_result=ResponseResult(code=0, reason=0),
            ),
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xD2,
                name="Get Package UUID",
                raw_body=b"\x00" * 15,
                response_result=ResponseResult(code=0, reason=0),
            ),
        ]

        for payload in examples:
            with self.subTest(packet_type=payload.packet_type):
                with self.assertRaises(ValidationError):
                    decode_payload(encode_payload(payload))

    def test_get_package_uuid_response_rejects_non_sixteen_byte_uuid(self):
        response = GetPackageUuidResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            uuid=b"\x00" * 15,
        )

        with self.assertRaises(EncodeError):
            encode_payload(response)


if __name__ == "__main__":
    unittest.main()
