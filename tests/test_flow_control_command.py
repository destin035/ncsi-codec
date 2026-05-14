import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec.models import RawPayload, ResponseResult, SetNcsiFlowControlCommand, SetNcsiFlowControlResponse


class FlowControlCommandTests(unittest.TestCase):
    def test_set_ncsi_flow_control_command_encodes_and_decodes_mode(self):
        command = SetNcsiFlowControlCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mode=3,
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a14220004000000000000000000000003ffffebac")
        self.assertEqual(decode_payload(encoded).payload, command)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_set_ncsi_flow_control_response_encodes_and_decodes_response_result(self):
        response = SetNcsiFlowControlResponse(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            ResponseResult(1, 2),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a94220004000000000000000000010002ffff6bac")
        self.assertEqual(decode_payload(encoded).payload, response)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_lenient_decode_preserves_flow_control_mode_with_reserved_field_diagnostic(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x14,
                name="Set NC-SI Flow Control",
                raw_body=b"\x00\x01\x00\x03",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        self.assertEqual(
            decoded.payload,
            SetNcsiFlowControlCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3),
        )
        self.assertEqual(decoded.diagnostics, ("reserved command fields",))

    def test_lenient_decode_preserves_flow_control_fields_with_invalid_body_length_diagnostic(self):
        malformed_command = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x14,
                name="Set NC-SI Flow Control",
                raw_body=b"\x00\x00\x00\x03\xff",
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_command)

        decoded_command = decode_payload(malformed_command, strict=False)

        self.assertEqual(
            decoded_command.payload,
            SetNcsiFlowControlCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3),
        )
        self.assertEqual(decoded_command.diagnostics, ("invalid known body length",))

        malformed_response = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x94,
                name="Set NC-SI Flow Control",
                raw_body=b"\xff",
                response_result=ResponseResult(1, 2),
            )
        )

        with self.assertRaises(ValidationError):
            decode_payload(malformed_response)

        decoded_response = decode_payload(malformed_response, strict=False)

        self.assertEqual(
            decoded_response.payload,
            SetNcsiFlowControlResponse(PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(1, 2)),
        )
        self.assertEqual(decoded_response.diagnostics, ("invalid known body length",))


if __name__ == "__main__":
    unittest.main()
