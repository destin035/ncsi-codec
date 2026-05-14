import unittest

from ncsi_codec import (
    ChannelId,
    DecodeError,
    InstanceId,
    PackageId,
    ValidationError,
    decode_payload,
    encode_payload,
)
from ncsi_codec.models import GetVersionIdCommand


VALID_GET_VERSION_ID = bytes.fromhex("0001002a152200000000000000000000ffffeab3")
VALID_GET_VERSION_ID_RESPONSE = bytes.fromhex(
    "0001002a952200280000000000000000"
    "00000000010203000000000066772d312e30000000000000"
    "01020304123456789abcdef000000157fffcbcfc"
)


class StrictLenientDecodeTests(unittest.TestCase):
    def test_lenient_decode_preserves_command_and_reports_invalid_checksum(self):
        invalid = VALID_GET_VERSION_ID[:-1] + b"\x00"

        with self.assertRaises(ValidationError):
            decode_payload(invalid)

        decoded = decode_payload(invalid, strict=False)

        self.assertEqual(
            decoded.payload,
            GetVersionIdCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
            ),
        )
        self.assertFalse(decoded.wire_checksum.valid)
        self.assertEqual(decoded.wire_checksum.value, 0xFFFFEA00)
        self.assertEqual(decoded.wire_checksum.calculated, 0xFFFFEAB3)
        self.assertEqual(decoded.diagnostics, ("invalid checksum",))
        self.assertEqual(decoded.trailing_bytes, b"")

    def test_lenient_decode_preserves_trailing_bytes(self):
        padded = VALID_GET_VERSION_ID + b"\xaa\xbb"

        with self.assertRaises(ValidationError):
            decode_payload(padded)

        decoded = decode_payload(padded, strict=False)

        self.assertEqual(
            decoded.payload,
            GetVersionIdCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
            ),
        )
        self.assertTrue(decoded.wire_checksum.valid)
        self.assertEqual(decoded.diagnostics, ("trailing bytes",))
        self.assertEqual(decoded.trailing_bytes, b"\xaa\xbb")

    def test_strict_decode_rejects_payload_padding_as_trailing_bytes(self):
        with self.assertRaises(ValidationError):
            decode_payload(VALID_GET_VERSION_ID + b"\x00")

    def test_lenient_decode_rejects_payload_length_that_points_past_input(self):
        claims_four_payload_bytes = bytearray(VALID_GET_VERSION_ID)
        claims_four_payload_bytes[7] = 4
        malformed = bytes(claims_four_payload_bytes)

        with self.assertRaises(ValidationError):
            decode_payload(malformed)
        with self.assertRaises(ValidationError):
            decode_payload(malformed, strict=False)

    def test_lenient_decode_reports_reserved_header_fields(self):
        reserved_set = bytearray(VALID_GET_VERSION_ID)
        reserved_set[2] = 1

        with self.assertRaises(ValidationError):
            decode_payload(bytes(reserved_set))

        decoded = decode_payload(bytes(reserved_set), strict=False)

        self.assertEqual(decoded.diagnostics, ("reserved header fields", "invalid checksum"))
        self.assertFalse(decoded.wire_checksum.valid)
        self.assertEqual(
            decoded.payload,
            GetVersionIdCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
            ),
        )

    def test_lenient_decode_rejects_too_truncated_input(self):
        with self.assertRaises(DecodeError):
            decode_payload(b"\x00\x01", strict=False)

    def test_checksum_override_builds_negative_test_payloads(self):
        command = GetVersionIdCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command, checksum_override=0x12345678)

        self.assertEqual(encoded.hex(), "0001002a15220000000000000000000012345678")
        with self.assertRaises(ValidationError):
            decode_payload(encoded)
        decoded = decode_payload(encoded, strict=False)
        self.assertEqual(decoded.wire_checksum.value, 0x12345678)
        self.assertEqual(decoded.wire_checksum.calculated, 0xFFFFEAB3)
        self.assertEqual(decoded.diagnostics, ("invalid checksum",))

    def test_lenient_decode_reports_invalid_known_body_length(self):
        shortened = (
            VALID_GET_VERSION_ID_RESPONSE[:7]
            + b"\x24"
            + VALID_GET_VERSION_ID_RESPONSE[8:16]
            + VALID_GET_VERSION_ID_RESPONSE[16:52]
            + b"\xff\xff\x00\x00"
        )

        with self.assertRaises(ValidationError):
            decode_payload(shortened)

        decoded = decode_payload(shortened, strict=False)

        self.assertEqual(decoded.diagnostics, ("invalid checksum", "invalid known body length"))
        self.assertEqual(decoded.payload.raw_body, shortened[16:52])


if __name__ == "__main__":
    unittest.main()
