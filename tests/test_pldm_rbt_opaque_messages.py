import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.errors import ValidationError
from ncsi_codec.models import (
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestCommand,
    QueryPendingNcPldmRequestResponse,
    RawPayload,
    ResponseResult,
    SendNcPldmReplyCommand,
    SendNcPldmReplyResponse,
)


class PldmRbtOpaqueMessageTests(unittest.TestCase):
    def test_pldm_request_command_preserves_opaque_standard_body(self):
        opaque_body = bytes.fromhex("80010203deadbe")
        command = PldmRequestOverNcsiOverRbtCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=opaque_body,
        )

        encoded = encode_payload(command)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, command)
        self.assertNotIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decoded.payload.opaque_body, opaque_body)
        self.assertEqual(decode_payload(encoded, strict=False).payload, command)

    def test_pldm_request_response_preserves_opaque_standard_body(self):
        opaque_body = bytes.fromhex("8001020300cafeba")
        response = PldmRequestOverNcsiOverRbtResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            opaque_body=opaque_body,
        )

        encoded = encode_payload(response)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertNotIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decoded.payload.opaque_body, opaque_body)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_query_pending_nc_pldm_request_command_round_trips(self):
        command = QueryPendingNcPldmRequestCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, command)
        self.assertNotIsInstance(decoded.payload, RawPayload)

    def test_query_pending_nc_pldm_request_response_may_have_no_opaque_body(self):
        response = QueryPendingNcPldmRequestResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            opaque_body=b"",
        )

        encoded = encode_payload(response)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertNotIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_send_nc_pldm_reply_command_preserves_opaque_standard_body(self):
        opaque_body = bytes.fromhex("8001020300cafeba")
        command = SendNcPldmReplyCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=opaque_body,
        )

        encoded = encode_payload(command)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, command)
        self.assertNotIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decoded.payload.opaque_body, opaque_body)

    def test_send_nc_pldm_reply_response_preserves_pending_request_flag(self):
        response = SendNcPldmReplyResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            pending_request=1,
        )

        encoded = encode_payload(response)

        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, response)
        self.assertNotIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decode_payload(encoded, strict=False).payload, response)

    def test_strict_decode_rejects_short_opaque_standard_body(self):
        malformed = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0x51,
            name="PLDM Request over NC-SI over RBT",
            raw_body=b"\x80\x01\x02",
        )

        with self.assertRaises(ValidationError):
            decode_payload(encode_payload(malformed))

    def test_lenient_decode_reports_send_reply_response_reserved_flag_bits(self):
        malformed = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xD7,
            name="Send NC PLDM Reply",
            response_result=ResponseResult(code=0, reason=0),
            raw_body=b"\x00\x00\x00\x81",
        )

        encoded = encode_payload(malformed)

        with self.assertRaises(ValidationError):
            decode_payload(encoded)
        decoded = decode_payload(encoded, strict=False)
        self.assertEqual(decoded.diagnostics, ("reserved response fields",))
        self.assertEqual(
            decoded.payload,
            SendNcPldmReplyResponse(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                response_result=ResponseResult(code=0, reason=0),
                pending_request=1,
            ),
        )


if __name__ == "__main__":
    unittest.main()
