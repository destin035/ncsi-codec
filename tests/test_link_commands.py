
from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import (
    AenEnableCommand,
    AenEnableResponse,
    AenModeFlags,
    DisableChannelNetworkTxCommand,
    DisableChannelNetworkTxResponse,
    EnableChannelNetworkTxCommand,
    EnableChannelNetworkTxResponse,
    GetLinkStatusCommand,
    GetLinkStatusResponse,
    LinkStatusFlags,
    ResponseResult,
    SetLinkCommand,
    SetLinkResponse,
)


class LinkCommandsTests:
    def test_set_link_command_preserves_raw_mode_values(self):
        command = SetLinkCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_mode=0x00000001,
            oem_link_mode=0x00000002,
        )

        encoded = encode_payload(command)

        assert encoded.hex() == \
            "0001002a0922000800000000000000000000000100000002fffff6a8"
        assert decode_payload(encoded).payload == command

    def test_set_link_response_encodes_and_decodes_response_result(self):
        response = SetLinkResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        assert encoded.hex() == "0001002a89220004000000000000000000000000ffff76af"
        assert decode_payload(encoded).payload == response

    def test_get_link_status_command_encodes_and_decodes_through_public_api(self):
        command = GetLinkStatusCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(command)

        assert encoded.hex() == "0001002a0a2200000000000000000000fffff5b3"
        assert decode_payload(encoded).payload == command

    def test_get_link_status_response_preserves_known_and_unknown_status_bits(self):
        response = GetLinkStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            link_status=LinkStatusFlags(raw=0x80000001),
            other_indications=0x40000000,
            oem_link_status=0x12345678,
        )

        encoded = encode_payload(response)

        assert encoded.hex() == \
            "0001002a8a2200100000000000000000" \
            "00000000800000014000000012345678fffe4cf6"
        decoded = decode_payload(encoded)
        assert decoded.payload == response
        assert decoded.payload.link_status.known_flags == ("link_up",)
        assert decoded.payload.link_status.unknown_mask == 0x80000000

    def test_network_tx_commands_encode_and_decode_through_public_api(self):
        examples = [
            (
                DisableChannelNetworkTxCommand(PackageId(1), ChannelId(2), InstanceId(42)),
                "0001002a072200000000000000000000fffff8b3",
            ),
            (
                EnableChannelNetworkTxCommand(PackageId(1), ChannelId(2), InstanceId(42)),
                "0001002a062200000000000000000000fffff9b3",
            ),
        ]

        for command, expected_hex in examples:
            encoded = encode_payload(command)

            assert encoded.hex() == expected_hex
            assert decode_payload(encoded).payload == command

    def test_network_tx_responses_encode_and_decode_response_result(self):
        examples = [
            (
                DisableChannelNetworkTxResponse(
                    PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(0, 0)
                ),
                "0001002a87220004000000000000000000000000ffff78af",
            ),
            (
                EnableChannelNetworkTxResponse(
                    PackageId(1), ChannelId(2), InstanceId(42), ResponseResult(0, 0)
                ),
                "0001002a86220004000000000000000000000000ffff79af",
            ),
        ]

        for response, expected_hex in examples:
            encoded = encode_payload(response)

            assert encoded.hex() == expected_hex
            assert decode_payload(encoded).payload == response

    def test_aen_enable_command_preserves_mode_flags_and_unknown_bits(self):
        command = AenEnableCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mc_id=5,
            mode=AenModeFlags(raw=0x80000007),
        )

        encoded = encode_payload(command)

        assert encoded.hex() == \
            "0001002a0822000800000000000000000000000580000007ffff779f"
        decoded = decode_payload(encoded)
        assert decoded.payload == command
        assert decoded.payload.mode.known_flags == ("link_status_change", "configuration_required", "host_driver_status_change")
        assert decoded.payload.mode.unknown_mask == 0x80000000

    def test_aen_enable_response_encodes_and_decodes_response_result(self):
        response = AenEnableResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
        )

        encoded = encode_payload(response)

        assert encoded.hex() == "0001002a88220004000000000000000000000000ffff77af"
        assert decode_payload(encoded).payload == response

    def test_link_status_failed_response_decodes_as_protocol_data(self):
        decoded = decode_payload(
            bytes.fromhex(
                "0001002a8a2200100000000000000000"
                "00010002000000000000000000000000ffff75a0"
            )
        )

        assert isinstance(decoded.payload, GetLinkStatusResponse)
        assert decoded.payload.response_result == ResponseResult(code=1, reason=2)
        assert decoded.payload.link_status.raw == 0
        assert decoded.wire_checksum.valid
