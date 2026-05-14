import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import (
    ClearInitialStateCommand,
    ClearInitialStateResponse,
    DeselectPackageCommand,
    DeselectPackageResponse,
    DisableChannelCommand,
    DisableChannelResponse,
    EnableChannelCommand,
    EnableChannelResponse,
    ResponseResult,
    ResetChannelCommand,
    ResetChannelResponse,
    SelectPackageCommand,
    SelectPackageResponse,
)


class LifecycleCommandsTests(unittest.TestCase):
    def test_clear_initial_state_command_encodes_and_decodes_through_public_api(self):
        command = ClearInitialStateCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a002200000000000000000000ffffffb3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_clear_initial_state_response_encodes_and_decodes_response_result(self):
        response = ClearInitialStateResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a80220004000000000000000000000000ffff7faf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_select_package_command_encodes_hardware_arbitration_byte(self):
        command = SelectPackageCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration=1,
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a01220004000000000000000000000001fffffeae")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_select_package_response_encodes_and_decodes_response_result(self):
        response = SelectPackageResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a81220004000000000000000000000000ffff7eaf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_deselect_package_command_encodes_and_decodes_through_public_api(self):
        command = DeselectPackageCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a022200000000000000000000fffffdb3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_deselect_package_response_encodes_and_decodes_response_result(self):
        response = DeselectPackageResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a82220004000000000000000000000000ffff7daf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_enable_channel_command_encodes_and_decodes_through_public_api(self):
        command = EnableChannelCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a032200000000000000000000fffffcb3")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_enable_channel_response_encodes_and_decodes_response_result(self):
        response = EnableChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a83220004000000000000000000000000ffff7caf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_disable_channel_command_encodes_allow_link_down_byte(self):
        command = DisableChannelCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            allow_link_down=1,
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a04220004000000000000000000000001fffffbae")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_disable_channel_response_encodes_and_decodes_response_result(self):
        response = DisableChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a84220004000000000000000000000000ffff7baf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_reset_channel_command_encodes_reserved_body(self):
        command = ResetChannelCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        self.assertEqual(encoded.hex(), "0001002a05220004000000000000000000000000fffffaaf")
        self.assertEqual(decode_payload(encoded).payload, command)

    def test_reset_channel_response_encodes_and_decodes_response_result(self):
        response = ResetChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a85220004000000000000000000000000ffff7aaf")
        self.assertEqual(decode_payload(encoded).payload, response)

    def test_lifecycle_models_reject_invalid_identifiers(self):
        with self.assertRaises(ValueError):
            EnableChannelCommand(
                package_id=PackageId(8),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
            )
        with self.assertRaises(ValueError):
            EnableChannelCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(32),
                instance_id=InstanceId(42),
            )
        with self.assertRaises(ValueError):
            EnableChannelCommand(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(256),
            )

    def test_lifecycle_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex("0001002a84220004000000000000000000010002ffff7bac")
        )

        self.assertIsInstance(decoded.payload, DisableChannelResponse)
        self.assertEqual(decoded.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertTrue(decoded.wire_checksum.valid)


if __name__ == "__main__":
    unittest.main()
