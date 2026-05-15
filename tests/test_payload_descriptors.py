import subprocess
import sys

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptor_for_model
from ncsi_codec.models import (
    ClearInitialStateCommand,
    ConfigurationRequiredAen,
    DeselectPackageCommand,
    DisableBroadcastFilteringCommand,
    DisableChannelResponse,
    DisableGlobalMulticastFilteringCommand,
    DisableVlanCommand,
    EnableBroadcastFilteringCommand,
    EnableVlanCommand,
    EnableChannelCommand,
    EnableGlobalMulticastFilteringCommand,
    GetLinkStatusCommand,
    GetLinkStatusResponse,
    GetControllerPacketStatisticsCommand,
    GetControllerPacketStatisticsResponse,
    GetNcsiPassThroughStatisticsCommand,
    GetNcsiPassThroughStatisticsResponse,
    GetNcsiStatisticsCommand,
    GetNcsiStatisticsResponse,
    GetPackageStatusResponse,
    GetMcMacAddressResponse,
    GetParametersResponse,
    GetVersionIdCommand,
    GetVersionIdResponse,
    HostDriverStatusFlags,
    HostNetworkControllerDriverStatusChangeAen,
    IanaEnterpriseNumber,
    LinkStatusChangeAen,
    LinkStatusFlags,
    OemControlCommand,
    OemControlResponse,
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestResponse,
    RawPayload,
    ResponseResult,
    SendNcPldmReplyCommand,
    SendNcPldmReplyResponse,
    SetVlanFilterCommand,
    SetLinkCommand,
    SetMacAddressCommand,
    SetNcsiFlowControlCommand,
)
import pytest


class PayloadDescriptorTests:
    def test_lifecycle_empty_command_descriptors_own_empty_body_behavior(self):
        examples = (
            (ClearInitialStateCommand, "Clear Initial State", "clear-initial-state"),
            (DeselectPackageCommand, "Deselect Package", "deselect-package"),
            (EnableChannelCommand, "Enable Channel", "enable-channel"),
        )

        for model, name, cli_name in examples:
            descriptor = descriptor_for_model(model)
            command = model(PackageId(1), ChannelId(2), InstanceId(42))

            assert descriptor.name == name
            assert descriptor.cli_name == cli_name
            assert descriptor.body_length == 0
            assert descriptor.body_fields == ()
            assert descriptor.encode_parameters == ()
            assert descriptor.encode_body(command) == b""
            assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b"") == \
                command
            with pytest.raises(ValidationError):
                descriptor.decode_body(
                    command.package_id,
                    command.channel_id,
                    command.instance_id,
                    b"\x00",
                )

    def test_simple_response_descriptors_own_response_result_body_behavior(self):
        descriptor = descriptor_for_model(DisableChannelResponse)
        response = DisableChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=1, reason=2),
        )

        assert descriptor.name == "Disable Channel"
        assert descriptor.cli_name == "disable-channel-response"
        assert descriptor.body_length == 4
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("response_code", 2, False), ("reason_code", 2, False))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--response-code", "--reason-code")
        assert descriptor.encode_body(response) == b"\x00\x01\x00\x02"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x01\x00\x02") == \
            response

        diagnostics = []
        assert descriptor.decode_body(
                response.package_id,
                response.channel_id,
                response.instance_id,
                b"\x00\x01\x00\x02\xff",
                strict=False,
                diagnostics=diagnostics,
            ) == \
            response
        assert diagnostics == ["invalid known body length"]

    def test_codecs_use_migrated_descriptor_lenient_body_diagnostics(self):
        malformed_command = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x00,
                name="Clear Initial State",
                raw_body=b"\xff",
            )
        )
        malformed_response = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x84,
                name="Disable Channel",
                response_result=ResponseResult(code=1, reason=2),
                raw_body=b"\xff",
            )
        )

        with pytest.raises(ValidationError):
            decode_payload(malformed_command)
        with pytest.raises(ValidationError):
            decode_payload(malformed_response)

        decoded_command = decode_payload(malformed_command, strict=False)
        decoded_response = decode_payload(malformed_response, strict=False)

        assert isinstance(decoded_command.payload, ClearInitialStateCommand)
        assert decoded_command.diagnostics == ("invalid known body length",)
        assert isinstance(decoded_response.payload, DisableChannelResponse)
        assert decoded_response.payload.response_result == ResponseResult(code=1, reason=2)
        assert decoded_response.diagnostics == ("invalid known body length",)

    def test_get_version_id_descriptors_expose_wire_body_and_cli_metadata(self):
        command = descriptor_for_model(GetVersionIdCommand)
        response = descriptor_for_model(GetVersionIdResponse)

        assert command.name == "Get Version ID"
        assert command.cli_name == "get-version-id"
        assert command.body_length == 0
        assert command.body_fields == ()
        assert command.encode_parameters == ()

        assert response.name == "Get Version ID"
        assert response.cli_name == "get-version-id-response"
        assert response.body_length == 40
        assert tuple((field.name, field.width, field.reserved) for field in response.body_fields) == \
            (
                ("response_code", 2, False),
                ("reason_code", 2, False),
                ("major", 1, False),
                ("minor", 1, False),
                ("update", 1, False),
                ("alpha1", 1, False),
                ("reserved", 3, True),
                ("alpha2", 1, False),
                ("firmware_name", 12, False),
                ("firmware_version", 4, False),
                ("pci_vendor_id", 2, False),
                ("pci_device_id", 2, False),
                ("pci_subsystem_vendor_id", 2, False),
                ("pci_subsystem_id", 2, False),
                ("manufacturer_id", 4, False),
            )
        assert tuple(parameter.option for parameter in response.encode_parameters) == \
            (
                "--response-code",
                "--reason-code",
                "--major",
                "--minor",
                "--update",
                "--alpha1",
                "--alpha2",
                "--firmware-name-hex",
                "--firmware-version",
                "--pci-vendor-id",
                "--pci-device-id",
                "--pci-subsystem-vendor-id",
                "--pci-subsystem-id",
                "--manufacturer-id",
            )

    def test_get_version_id_response_descriptor_owns_body_validation_and_round_trip(self):
        descriptor = descriptor_for_model(GetVersionIdResponse)
        response = _get_version_id_response()

        body = descriptor.encode_body(response)

        assert body.hex() == \
            "00000000010203000000000066772d312e30000000000000" \
            "01020304123456789abcdef000000157"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body) == response

        with pytest.raises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body[:-4])
        with pytest.raises(ValidationError):
            descriptor.decode_body(
                response.package_id,
                response.channel_id,
                response.instance_id,
                body[:8] + b"\x00\x00\x01" + body[11:],
            )

    def test_get_version_id_codecs_use_descriptor_body_behavior_at_public_entry_points(self):
        response = _get_version_id_response()
        malformed = bytearray(encode_payload(response))
        malformed[24:27] = b"\x00\x00\x01"
        malformed[-4:] = b"\xff\xfc\xbc\xfb"

        with pytest.raises(ValidationError):
            decode_payload(bytes(malformed))

        decoded = decode_payload(bytes(malformed), strict=False)

        assert decoded.payload == response
        assert decoded.diagnostics == ("invalid checksum", "reserved response fields")

    def test_cli_uses_descriptor_metadata_for_get_version_id_response_encode_and_decode(self):
        encoded = _run_cli(
            "encode",
            "get-version-id-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "0",
            "--reason-code",
            "0",
            "--major",
            "1",
            "--minor",
            "2",
            "--update",
            "3",
            "--alpha1",
            "0",
            "--alpha2",
            "0",
            "--firmware-name-hex",
            "66772d312e30",
            "--firmware-version",
            "0x01020304",
            "--pci-vendor-id",
            "0x1234",
            "--pci-device-id",
            "0x5678",
            "--pci-subsystem-vendor-id",
            "0x9abc",
            "--pci-subsystem-id",
            "0xdef0",
            "--manufacturer-id",
            "0x000157",
        )

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == \
            "0001002a952200280000000000000000" \
            "00000000010203000000000066772d312e30000000000000" \
            "01020304123456789abcdef000000157fffcbcfc"

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        assert decoded_json.returncode == 0, decoded_json.stderr
        assert '"name": "Get Version ID"' in decoded_json.stdout
        assert '"firmware_name_hex": "66772d312e30"' in decoded_json.stdout

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        assert decoded_human.returncode == 0, decoded_human.stderr
        assert "Control Response: Get Version ID" in decoded_human.stdout
        assert "Firmware Name: fw-1.0" in decoded_human.stdout

    def test_set_link_command_descriptor_owns_fixed_body_and_cli_metadata(self):
        descriptor = descriptor_for_model(SetLinkCommand)
        command = SetLinkCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_mode=1,
            oem_link_mode=2,
        )

        assert descriptor.name == "Set Link"
        assert descriptor.cli_name == "set-link"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("link_mode", 4, False), ("oem_link_mode", 4, False))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--link-mode", "--oem-link-mode")
        assert descriptor.encode_body(command) == b"\x00\x00\x00\x01\x00\x00\x00\x02"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command

    def test_configuration_empty_command_descriptors_own_empty_body_behavior(self):
        examples = (
            (GetLinkStatusCommand, "Get Link Status", "get-link-status"),
            (DisableVlanCommand, "Disable VLAN", "disable-vlan"),
            (DisableBroadcastFilteringCommand, "Disable Broadcast Filtering", "disable-broadcast-filtering"),
            (
                DisableGlobalMulticastFilteringCommand,
                "Disable Global Multicast Filtering",
                "disable-global-multicast-filtering",
            ),
        )

        for model, name, cli_name in examples:
            descriptor = descriptor_for_model(model)
            command = model(PackageId(1), ChannelId(2), InstanceId(42))

            assert descriptor.name == name
            assert descriptor.cli_name == cli_name
            assert descriptor.body_length == 0
            assert descriptor.body_fields == ()
            assert descriptor.encode_parameters == ()
            assert descriptor.encode_body(command) == b""
            assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b"") == \
                command

    def test_get_link_status_response_descriptor_preserves_semantic_bitfield_presentation(self):
        descriptor = descriptor_for_model(GetLinkStatusResponse)
        response = GetLinkStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            link_status=LinkStatusFlags(0x80000001),
            other_indications=0x40000000,
            oem_link_status=0x12345678,
        )

        assert descriptor.name == "Get Link Status"
        assert descriptor.cli_name == "get-link-status-response"
        assert descriptor.body_length == 16
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (
                ("response_code", 2, False),
                ("reason_code", 2, False),
                ("link_status", 4, False),
                ("other_indications", 4, False),
                ("oem_link_status", 4, False),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--link-status", "--other-indications", "--oem-link-status")
        assert descriptor.encode_body(response).hex() == "00000000800000014000000012345678"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)) == \
            response
        assert descriptor.to_json(response)["link_status"] == \
            {"raw": 0x80000001, "known_flags": ["link_up"], "unknown_mask": 0x80000000}
        assert "Known Link Status Flags: link_up" in descriptor.human_body_lines(response)
        assert tuple((field.name, field.presentation) for field in descriptor.payload_fields) == \
            (
                ("link_status", "bitfield"),
                ("other_indications", "hex"),
                ("oem_link_status", "hex"),
            )

    def test_payload_field_bitfield_presentation_drives_cli_decode_output(self):
        encoded = _run_cli(
            "encode",
            "get-link-status-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--link-status",
            "0x80000001",
            "--other-indications",
            "0x40000000",
            "--oem-link-status",
            "0x12345678",
        )

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == \
            "0001002a8a220010000000000000000000000000800000014000000012345678fffe4cf6"

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        assert decoded_json.returncode == 0, decoded_json.stderr
        assert '"link_status": {"known_flags": ["link_up"], "raw": 2147483649, "unknown_mask": 2147483648}' in decoded_json.stdout

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        assert decoded_human.returncode == 0, decoded_human.stderr
        assert "Known Link Status Flags: link_up" in decoded_human.stdout
        assert "Unknown Link Status Mask: 0x80000000" in decoded_human.stdout

    def test_link_status_change_aen_descriptor_preserves_semantic_bitfield_presentation(self):
        descriptor = descriptor_for_model(LinkStatusChangeAen)
        aen = LinkStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_status=LinkStatusFlags(0x80000001),
            oem_link_status=0x11223344,
        )

        assert descriptor.name == "Link Status Change"
        assert descriptor.cli_name == "link-status-change-aen"
        assert descriptor.body_length == 12
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (
                ("reserved", 3, True),
                ("aen_type", 1, False),
                ("link_status", 4, False),
                ("oem_link_status", 4, False),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--link-status", "--oem-link-status")
        assert descriptor.encode_body(aen).hex() == "000000008000000111223344"
        assert descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)) == \
            aen
        assert descriptor.to_json(aen)["link_status"] == \
            {"raw": 0x80000001, "known_flags": ["link_up"], "unknown_mask": 0x80000000}
        assert "Known Link Status Flags: link_up" in descriptor.human_body_lines(aen)

    def test_configuration_required_aen_descriptor_owns_empty_event_body(self):
        descriptor = descriptor_for_model(ConfigurationRequiredAen)
        aen = ConfigurationRequiredAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        assert descriptor.name == "Configuration Required"
        assert descriptor.cli_name == "configuration-required-aen"
        assert descriptor.body_length == 4
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("reserved", 3, True), ("aen_type", 1, False))
        assert descriptor.encode_parameters == ()
        assert descriptor.encode_body(aen).hex() == "00000001"
        assert descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)) == \
            aen
        assert descriptor.to_json(aen)["aen_type"] == 1
        assert "AEN Type: 1" in descriptor.human_body_lines(aen)

    def test_host_driver_status_change_aen_descriptor_preserves_semantic_bitfield_presentation(self):
        descriptor = descriptor_for_model(HostNetworkControllerDriverStatusChangeAen)
        aen = HostNetworkControllerDriverStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            host_driver_status=HostDriverStatusFlags(0x80000001),
        )

        assert descriptor.name == "Host Network Controller Driver Status Change"
        assert descriptor.cli_name == "host-driver-status-change-aen"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (
                ("reserved", 3, True),
                ("aen_type", 1, False),
                ("host_driver_status", 4, False),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--host-driver-status",)
        assert descriptor.encode_body(aen).hex() == "0000000280000001"
        assert descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)) == \
            aen
        assert descriptor.to_json(aen)["host_driver_status"] == \
            {"raw": 0x80000001, "known_flags": ["host_driver_ready"], "unknown_mask": 0x80000000}
        assert "Known Host Driver Status Flags: host_driver_ready" in descriptor.human_body_lines(aen)

    def test_set_vlan_filter_command_descriptor_owns_reserved_wire_fields(self):
        descriptor = descriptor_for_model(SetVlanFilterCommand)
        command = SetVlanFilterCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            vlan_id=0x1234,
            filter_index=5,
            enable=1,
        )

        assert descriptor.name == "Set VLAN Filter"
        assert descriptor.cli_name == "set-vlan-filter"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (
                ("reserved", 2, True),
                ("vlan_id", 2, False),
                ("reserved", 2, True),
                ("filter_index", 1, False),
                ("enable", 1, False),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--vlan-id", "--filter-index", "--enable")
        assert descriptor.encode_body(command).hex() == "0000123400000501"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command

    def test_enable_vlan_command_descriptor_owns_reserved_wire_fields(self):
        descriptor = descriptor_for_model(EnableVlanCommand)
        command = EnableVlanCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3)

        assert descriptor.name == "Enable VLAN"
        assert descriptor.cli_name == "enable-vlan"
        assert descriptor.body_length == 4
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("reserved", 3, True), ("mode", 1, False))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--mode",)
        assert descriptor.encode_body(command) == b"\x00\x00\x00\x03"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command

    def test_flow_control_command_descriptor_owns_reserved_wire_fields(self):
        descriptor = descriptor_for_model(SetNcsiFlowControlCommand)
        command = SetNcsiFlowControlCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3)

        assert descriptor.name == "Set NC-SI Flow Control"
        assert descriptor.cli_name == "set-ncsi-flow-control"
        assert descriptor.body_length == 4
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("reserved", 3, True), ("mode", 1, False))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--mode",)
        assert descriptor.encode_body(command) == b"\x00\x00\x00\x03"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command

    def test_set_mac_address_command_descriptor_owns_fixed_body_and_cli_metadata(self):
        descriptor = descriptor_for_model(SetMacAddressCommand)
        command = SetMacAddressCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_address=b"\x0a\x0b\x0c\x0d\x0e\x0f",
            mac_address_index=5,
            address_type_and_operation=1,
        )

        assert descriptor.name == "Set MAC Address"
        assert descriptor.cli_name == "set-mac-address"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (
                ("mac_address", 6, False),
                ("mac_address_index", 1, False),
                ("address_type_and_operation", 1, False),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--mac-address", "--mac-address-index", "--address-type-and-operation")
        assert descriptor.encode_body(command).hex() == "0a0b0c0d0e0f0501"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command
        assert descriptor.to_json(command)["mac_address_hex"] == "0a0b0c0d0e0f"

    def test_filter_mode_command_descriptors_own_fixed_body_and_cli_metadata(self):
        examples = (
            (
                EnableBroadcastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=0x11223344),
                "Enable Broadcast Filtering",
                "enable-broadcast-filtering",
                "Broadcast Filtering Mode: 0x11223344",
            ),
            (
                EnableGlobalMulticastFilteringCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=0x55667788),
                "Enable Global Multicast Filtering",
                "enable-global-multicast-filtering",
                "Global Multicast Filtering Mode: 0x55667788",
            ),
        )

        for command, name, cli_name, human_line in examples:
            descriptor = descriptor_for_model(type(command))

            assert descriptor.name == name
            assert descriptor.cli_name == cli_name
            assert descriptor.body_length == 4
            assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
                (("mode", 4, False),)
            assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--mode",)
            assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == command
            assert descriptor.to_json(command)["mode"] == command.mode
            assert human_line in descriptor.human_body_lines(command)

    def test_statistics_descriptors_define_counter_order_widths_and_labels(self):
        command_examples = (
            (GetControllerPacketStatisticsCommand, "Get Controller Packet Statistics", "get-controller-packet-statistics"),
            (GetNcsiStatisticsCommand, "Get NC-SI Statistics", "get-ncsi-statistics"),
            (
                GetNcsiPassThroughStatisticsCommand,
                "Get NC-SI Pass-through Statistics",
                "get-ncsi-pass-through-statistics",
            ),
        )
        for model, name, cli_name in command_examples:
            descriptor = descriptor_for_model(model)
            assert descriptor.name == name
            assert descriptor.cli_name == cli_name
            assert descriptor.body_length == 0
            assert descriptor.body_fields == ()
            assert descriptor.encode_parameters == ()

        response_examples = (
            (
                GetControllerPacketStatisticsResponse,
                204,
                (
                    ("counter_cleared", 8, "Counter Cleared"),
                    ("rx_bytes", 8, "RX Bytes"),
                    ("tx_bytes", 8, "TX Bytes"),
                    ("rx_unicast_packets", 8, "RX Unicast Packets"),
                    ("rx_multicast_packets", 8, "RX Multicast Packets"),
                    ("rx_broadcast_packets", 8, "RX Broadcast Packets"),
                    ("tx_unicast_packets", 8, "TX Unicast Packets"),
                    ("tx_multicast_packets", 8, "TX Multicast Packets"),
                    ("tx_broadcast_packets", 8, "TX Broadcast Packets"),
                    ("fcs_errors", 4, "FCS Errors"),
                    ("alignment_errors", 4, "Alignment Errors"),
                    ("false_carrier_detections", 4, "False Carrier Detections"),
                    ("rx_runt_packets", 4, "RX Runt Packets"),
                    ("rx_jabber_packets", 4, "RX Jabber Packets"),
                    ("rx_pause_xon_frames", 4, "RX Pause XON Frames"),
                    ("rx_pause_xoff_frames", 4, "RX Pause XOFF Frames"),
                    ("tx_pause_xon_frames", 4, "TX Pause XON Frames"),
                    ("tx_pause_xoff_frames", 4, "TX Pause XOFF Frames"),
                    ("tx_single_collision_frames", 4, "TX Single Collision Frames"),
                    ("tx_multiple_collision_frames", 4, "TX Multiple Collision Frames"),
                    ("tx_late_collision_frames", 4, "TX Late Collision Frames"),
                    ("tx_excessive_collision_frames", 4, "TX Excessive Collision Frames"),
                    ("rx_control_frames", 4, "RX Control Frames"),
                    ("rx_64_byte_frames", 4, "RX 64 Byte Frames"),
                    ("rx_65_to_127_byte_frames", 4, "RX 65 To 127 Byte Frames"),
                    ("rx_128_to_255_byte_frames", 4, "RX 128 To 255 Byte Frames"),
                    ("rx_256_to_511_byte_frames", 4, "RX 256 To 511 Byte Frames"),
                    ("rx_512_to_1023_byte_frames", 4, "RX 512 To 1023 Byte Frames"),
                    ("rx_1024_to_1522_byte_frames", 4, "RX 1024 To 1522 Byte Frames"),
                    ("rx_1523_to_9022_byte_frames", 4, "RX 1523 To 9022 Byte Frames"),
                    ("tx_64_byte_frames", 4, "TX 64 Byte Frames"),
                    ("tx_65_to_127_byte_frames", 4, "TX 65 To 127 Byte Frames"),
                    ("tx_128_to_255_byte_frames", 4, "TX 128 To 255 Byte Frames"),
                    ("tx_256_to_511_byte_frames", 4, "TX 256 To 511 Byte Frames"),
                    ("tx_512_to_1023_byte_frames", 4, "TX 512 To 1023 Byte Frames"),
                    ("tx_1024_to_1522_byte_frames", 4, "TX 1024 To 1522 Byte Frames"),
                    ("tx_1523_to_9022_byte_frames", 4, "TX 1523 To 9022 Byte Frames"),
                    ("rx_valid_bytes", 8, "RX Valid Bytes"),
                    ("rx_error_runt_packets", 4, "RX Error Runt Packets"),
                    ("rx_error_jabber_packets", 4, "RX Error Jabber Packets"),
                ),
            ),
            (
                GetNcsiStatisticsResponse,
                32,
                (
                    ("rx_commands", 4, "RX Commands"),
                    ("dropped_commands", 4, "Dropped Commands"),
                    ("command_type_errors", 4, "Command Type Errors"),
                    ("command_checksum_errors", 4, "Command Checksum Errors"),
                    ("rx_packets", 4, "RX Packets"),
                    ("tx_packets", 4, "TX Packets"),
                    ("tx_aen_packets", 4, "TX AEN Packets"),
                ),
            ),
            (
                GetNcsiPassThroughStatisticsResponse,
                40,
                (
                    ("tx_packets", 4, "TX Packets"),
                    ("tx_dropped_packets", 4, "TX Dropped Packets"),
                    ("tx_channel_errors", 4, "TX Channel Errors"),
                    ("tx_undersize_errors", 4, "TX Undersize Errors"),
                    ("rx_packets", 4, "RX Packets"),
                    ("rx_dropped_packets", 4, "RX Dropped Packets"),
                    ("rx_channel_errors", 4, "RX Channel Errors"),
                    ("rx_undersize_errors", 4, "RX Undersize Errors"),
                    ("rx_oversize_errors", 4, "RX Oversize Errors"),
                ),
            ),
        )
        for model, body_length, counters in response_examples:
            descriptor = descriptor_for_model(model)
            assert descriptor.body_length == body_length
            assert tuple((field.name, field.width, field.label) for field in descriptor.body_fields[2:]) == \
                counters
            assert tuple(parameter.option for parameter in descriptor.encode_parameters[2:]) == \
                tuple("--" + field.replace("_", "-") for field, _width, _label in counters)

    def test_get_parameters_response_descriptor_derives_counts_from_list_fields(self):
        descriptor = descriptor_for_model(GetParametersResponse)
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

        assert descriptor.name == "Get Parameters"
        assert descriptor.cli_name == "get-parameters-response"
        assert descriptor.body_length == 32
        assert tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields) == \
            (
                ("response_code", 2, False, False),
                ("reason_code", 2, False, False),
                ("mac_address_count", 1, False, False),
                ("reserved", 2, True, False),
                ("mac_address_enable_flags", 1, False, False),
                ("vlan_tag_count", 1, False, False),
                ("reserved", 1, True, False),
                ("vlan_tag_enable_flags", 2, False, False),
                ("link_mode", 4, False, False),
                ("broadcast_filter_mode", 4, False, False),
                ("valid_modes", 4, False, False),
                ("vlan_mode", 1, False, False),
                ("flow_control_mode", 1, False, False),
                ("reserved", 2, True, False),
                ("aen_control_mode", 4, False, False),
                ("mac_addresses", 6, False, True),
                ("vlan_tags", 2, False, True),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            (
                "--response-code",
                "--reason-code",
                "--mac-address-enable-flags",
                "--vlan-tag-enable-flags",
                "--link-mode",
                "--broadcast-filter-mode",
                "--valid-modes",
                "--vlan-mode",
                "--flow-control-mode",
                "--aen-control-mode",
                "--mac-address",
                "--vlan-tag",
            )
        assert descriptor.encode_body(response).hex() == \
            "00000000020000a5020000030001000100010203" \
            "0400000105060000000000090a0b0c0d0e0f" \
            "1a1b1c1d1e1f12345678"

    def test_get_parameters_response_descriptor_validates_observed_count_fields_on_decode(self):
        descriptor = descriptor_for_model(GetParametersResponse)
        body = bytes.fromhex(
            "00000000020000a5010000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f1234"
        )

        with pytest.raises(ValidationError):
            descriptor.decode_body(PackageId(1), ChannelId(2), InstanceId(42), body)

        diagnostics = []
        decoded = descriptor.decode_body(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            body,
            strict=False,
            diagnostics=diagnostics,
        )

        assert diagnostics == ["list count fields do not match body length"]
        assert decoded.mac_address_count == 1
        assert decoded.vlan_tag_count == 0
        assert decoded.mac_addresses == (b"\x0a\x0b\x0c\x0d\x0e\x0f",)
        assert decoded.vlan_tags == ()

    def test_get_mc_mac_address_response_descriptor_derives_count_from_address_list(self):
        descriptor = descriptor_for_model(GetMcMacAddressResponse)
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(
                b"\x0a\x0b\x0c\x0d\x0e\x0f",
                b"\x1a\x1b\x1c\x1d\x1e\x1f",
            ),
        )

        assert descriptor.name == "Get MC MAC Address"
        assert descriptor.cli_name == "get-mc-mac-address-response"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields) == \
            (
                ("response_code", 2, False, False),
                ("reason_code", 2, False, False),
                ("address_count", 1, False, False),
                ("reserved", 3, True, False),
                ("mac_addresses", 6, False, True),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--mac-address",)
        assert descriptor.encode_body(response).hex() == \
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1f"

    def test_get_mc_mac_address_response_descriptor_validates_observed_count_field_on_decode(self):
        descriptor = descriptor_for_model(GetMcMacAddressResponse)
        body = bytes.fromhex("00000000020000000a0b0c0d0e0f")

        with pytest.raises(ValidationError):
            descriptor.decode_body(PackageId(1), ChannelId(2), InstanceId(42), body)

        diagnostics = []
        decoded = descriptor.decode_body(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            body,
            strict=False,
            diagnostics=diagnostics,
        )

        assert diagnostics == ["list count fields do not match body length"]
        assert decoded.mac_addresses == (b"\x0a\x0b\x0c\x0d\x0e\x0f",)

    def test_payload_field_count_tracer_does_not_expose_derivable_count_field(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
        )

        assert not hasattr(response, "address_count")

    def test_payload_field_count_tracer_derives_count_and_reserved_fields(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(
                b"\x0a\x0b\x0c\x0d\x0e\x0f",
                b"\x1a\x1b\x1c\x1d\x1e\x1f",
            ),
        )

        encoded = encode_payload(response)

        assert encoded.hex() == \
            "0001002ad82200140000000000000000" \
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21"
        assert decode_payload(encoded).payload == response

    def test_payload_field_count_tracer_validates_reserved_and_count_fields(self):
        reserved_nonzero = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xD8,
                name="Get MC MAC Address",
                response_result=ResponseResult(code=0, reason=0),
                raw_body=b"\x01\x00\x01\x02\x0a\x0b\x0c\x0d\x0e\x0f",
            )
        )
        count_mismatch = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xD8,
                name="Get MC MAC Address",
                response_result=ResponseResult(code=0, reason=0),
                raw_body=b"\x02\x00\x00\x00\x0a\x0b\x0c\x0d\x0e\x0f",
            )
        )

        with pytest.raises(ValidationError):
            decode_payload(reserved_nonzero)
        with pytest.raises(ValidationError):
            decode_payload(count_mismatch)

        decoded_reserved = decode_payload(reserved_nonzero, strict=False)
        decoded_count = decode_payload(count_mismatch, strict=False)

        assert decoded_reserved.diagnostics == ("reserved response fields",)
        assert decoded_count.diagnostics == ("list count fields do not match body length",)

    def test_payload_field_tracer_derives_get_package_status_response_behavior(self):
        descriptor = descriptor_for_model(GetPackageStatusResponse)
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            hardware_arbitration_status=0x11223344,
        )

        assert tuple((field.name, field.width, field.presentation) for field in descriptor.payload_fields) == \
            (("hardware_arbitration_status", 4, "hex"),)
        assert descriptor.encode_body(response).hex() == "0000000011223344"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)) == \
            response
        assert descriptor.to_json(response) == \
            {
                "kind": "control_response",
                "name": "Get Package Status",
                "response_result": {"code": 0, "reason": 0},
                "hardware_arbitration_status": 0x11223344,
            }
        assert "Hardware Arbitration Status: 0x11223344" in descriptor.human_body_lines(response)

    def test_payload_field_tracer_round_trips_get_package_status_response_through_codec(self):
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            hardware_arbitration_status=0x11223344,
        )

        encoded = encode_payload(response)

        assert encoded.hex() == "0001002a9b22000800000000000000000000000011223344ffff2045"
        assert decode_payload(encoded).payload == response

    def test_payload_field_response_result_is_descriptor_owned_for_encoding(self):
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration_status=0x11223344,
        )

        encoded = encode_payload(response)

        assert encoded.hex() == "0001002a9b22000800000000000000000000000011223344ffff2045"

    def test_payload_field_response_result_is_descriptor_owned_for_decoding(self):
        expected = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration_status=0x11223344,
        )

        decoded = decode_payload(bytes.fromhex("0001002a9b22000800000000000000000001000211223344ffff2042"))

        assert decoded.payload == expected
        assert decoded.response_result == ResponseResult(code=1, reason=2)

    def test_payload_field_tracer_drives_get_package_status_response_cli_encode_and_decode(self):
        encoded = _run_cli(
            "encode",
            "get-package-status-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--hardware-arbitration-status",
            "0x11223344",
        )

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == "0001002a9b22000800000000000000000000000011223344ffff2045"

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        assert decoded_json.returncode == 0, decoded_json.stderr
        assert '"hardware_arbitration_status": 287454020' in decoded_json.stdout

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        assert decoded_human.returncode == 0, decoded_human.stderr
        assert "Hardware Arbitration Status: 0x11223344" in decoded_human.stdout

    def test_payload_field_response_result_is_descriptor_owned_for_cli_encode_and_decode(self):
        encoded = _run_cli(
            "encode",
            "get-package-status-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--hardware-arbitration-status",
            "0x11223344",
        )

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == "0001002a9b22000800000000000000000000000011223344ffff2045"

        decoded_json = _run_cli(
            "decode",
            "--hex",
            "0001002a9b22000800000000000000000001000211223344ffff2042",
            "--json",
        )
        assert decoded_json.returncode == 0, decoded_json.stderr
        assert '"response_result": {"code": 1, "reason": 2}' in decoded_json.stdout

        decoded_human = _run_cli(
            "decode",
            "--hex",
            "0001002a9b22000800000000000000000001000211223344ffff2042",
        )
        assert decoded_human.returncode == 0, decoded_human.stderr
        assert "Response Code: 1" in decoded_human.stdout
        assert "Reason Code: 2" in decoded_human.stdout

    def test_payload_field_response_result_malformed_body_strict_and_lenient_decode(self):
        malformed = encode_payload(
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x9B,
                name="Get Package Status",
                response_result=ResponseResult(code=1, reason=2),
                raw_body=b"\x11\x22\x33",
            )
        )

        with pytest.raises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        assert isinstance(decoded.payload, RawPayload)
        assert decoded.payload.response_result == None
        assert decoded.response_result == None
        assert decoded.diagnostics == ("invalid known body length",)

    def test_opaque_standard_body_command_descriptor_preserves_nested_bytes(self):
        descriptor = descriptor_for_model(PldmRequestOverNcsiOverRbtCommand)
        command = PldmRequestOverNcsiOverRbtCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=bytes.fromhex("80010203deadbe"),
        )

        assert descriptor.name == "PLDM Request over NC-SI over RBT"
        assert descriptor.cli_name == "pldm-request-over-ncsi-over-rbt"
        assert descriptor.body_length == 0
        assert tuple((field.name, field.width, field.repeated) for field in descriptor.body_fields) == \
            (("opaque_body", 1, True),)
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--opaque-body",)
        assert descriptor.encode_body(command).hex() == "80010203deadbe"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command
        assert descriptor.to_json(command)["opaque_body_hex"] == "80010203deadbe"
        assert "Opaque Standard Body: 80010203deadbe" in descriptor.human_body_lines(command)

        with pytest.raises(ValidationError):
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b"\x80\x01\x02")

    def test_opaque_standard_body_response_descriptor_preserves_nested_bytes(self):
        descriptor = descriptor_for_model(PldmRequestOverNcsiOverRbtResponse)
        response = PldmRequestOverNcsiOverRbtResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            opaque_body=bytes.fromhex("8001020300cafeba"),
        )

        assert descriptor.name == "PLDM Request over NC-SI over RBT"
        assert descriptor.cli_name == "pldm-request-over-ncsi-over-rbt-response"
        assert descriptor.body_length == 4
        assert tuple((field.name, field.width, field.repeated) for field in descriptor.body_fields) == \
            (("response_code", 2, False), ("reason_code", 2, False), ("opaque_body", 1, True))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--response-code", "--reason-code", "--opaque-body")
        assert descriptor.encode_body(response).hex() == "000000008001020300cafeba"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)) == \
            response
        assert descriptor.to_json(response)["opaque_body_hex"] == "8001020300cafeba"
        assert "Opaque Standard Body: 8001020300cafeba" in descriptor.human_body_lines(response)

        with pytest.raises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x00\x00")
        with pytest.raises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x00\x00\x00\x80")

    def test_opaque_standard_body_response_descriptor_allows_empty_body_when_standard_allows_it(self):
        descriptor = descriptor_for_model(QueryPendingNcPldmRequestResponse)
        empty_response = QueryPendingNcPldmRequestResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            opaque_body=b"",
        )
        non_empty_response = QueryPendingNcPldmRequestResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            opaque_body=bytes.fromhex("8001020300cafeba"),
        )

        assert descriptor.name == "Query Pending NC PLDM Request"
        assert descriptor.cli_name == "query-pending-nc-pldm-request-response"
        assert descriptor.encode_body(empty_response).hex() == "00000000"
        assert descriptor.decode_body(
                empty_response.package_id,
                empty_response.channel_id,
                empty_response.instance_id,
                descriptor.encode_body(empty_response),
            ) == \
            empty_response
        assert descriptor.encode_body(non_empty_response).hex() == "000000008001020300cafeba"
        assert descriptor.decode_body(
                non_empty_response.package_id,
                non_empty_response.channel_id,
                non_empty_response.instance_id,
                descriptor.encode_body(non_empty_response),
            ) == \
            non_empty_response

    def test_send_nc_pldm_reply_command_descriptor_preserves_opaque_standard_body(self):
        descriptor = descriptor_for_model(SendNcPldmReplyCommand)
        command = SendNcPldmReplyCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=bytes.fromhex("8001020300cafeba"),
        )

        assert descriptor.name == "Send NC PLDM Reply"
        assert descriptor.cli_name == "send-nc-pldm-reply"
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == ("--opaque-body",)
        assert descriptor.encode_body(command).hex() == "8001020300cafeba"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command
        assert descriptor.to_json(command)["opaque_body_hex"] == "8001020300cafeba"

    def test_send_nc_pldm_reply_response_descriptor_owns_reserved_flag_validation(self):
        descriptor = descriptor_for_model(SendNcPldmReplyResponse)
        response = SendNcPldmReplyResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            pending_request=1,
        )

        assert descriptor.name == "Send NC PLDM Reply"
        assert descriptor.cli_name == "send-nc-pldm-reply-response"
        assert descriptor.body_length == 8
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
            (("response_code", 2, False), ("reason_code", 2, False), ("reserved", 3, True), ("pending_request", 1, False))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--response-code", "--reason-code", "--pending-request")
        assert descriptor.encode_body(response).hex() == "0000000000000001"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)) == \
            response
        assert descriptor.to_json(response)["pending_request"] == 1
        assert "Pending Request: 1" in descriptor.human_body_lines(response)

        with pytest.raises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x00\x00\x00\x00\x00\x00\x81")

        diagnostics = []
        decoded = descriptor.decode_body(
            response.package_id,
            response.channel_id,
            response.instance_id,
            b"\x00\x00\x00\x00\x00\x00\x00\x81",
            strict=False,
            diagnostics=diagnostics,
        )
        assert decoded == response
        assert diagnostics == ["reserved response fields"]

    def test_oem_control_command_descriptor_models_envelope_and_preserves_raw_body(self):
        descriptor = descriptor_for_model(OemControlCommand)
        command = OemControlCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xde\xad\xbe\xef",
        )

        assert descriptor.name == "OEM"
        assert descriptor.cli_name == "oem-command"
        assert tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields) == \
            (("reserved", 1, True, False), ("iana_enterprise_number", 3, False, False), ("raw_body", 1, False, True))
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--iana-enterprise-number", "--raw-body")
        assert descriptor.encode_body(command).hex() == "00112233deadbeef"
        assert descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)) == \
            command
        assert descriptor.to_json(command)["iana_enterprise_number"] == {"value": 0x112233, "hex": "0x112233"}
        assert descriptor.to_json(command)["raw_body_hex"] == "deadbeef"
        assert "Raw Body: deadbeef" in descriptor.human_body_lines(command)

    def test_oem_control_response_descriptor_models_result_envelope_and_preserves_raw_body(self):
        descriptor = descriptor_for_model(OemControlResponse)
        response = OemControlResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=1, reason=2),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xca\xfe\xba\xbe",
        )

        assert descriptor.name == "OEM"
        assert descriptor.cli_name == "oem-response"
        assert tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields) == \
            (
                ("response_code", 2, False, False),
                ("reason_code", 2, False, False),
                ("reserved", 1, True, False),
                ("iana_enterprise_number", 3, False, False),
                ("raw_body", 1, False, True),
            )
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            ("--response-code", "--reason-code", "--iana-enterprise-number", "--raw-body")
        assert descriptor.encode_body(response).hex() == "0001000200112233cafebabe"
        assert descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)) == \
            response
        assert descriptor.to_json(response)["iana_enterprise_number"] == {"value": 0x112233, "hex": "0x112233"}
        assert descriptor.to_json(response)["raw_body_hex"] == "cafebabe"
        assert "Response Code: 1" in descriptor.human_body_lines(response)
        assert "Raw Body: cafebabe" in descriptor.human_body_lines(response)

    def test_cli_uses_descriptor_metadata_for_oem_encode_and_decode(self):
        encoded = _run_cli(
            "encode",
            "oem-command",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--iana-enterprise-number",
            "0x112233",
            "--raw-body",
            "deadbeef",
        )

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == "0001002a50220008000000000000000000112233deadbeeffffdefcb"

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        assert decoded_json.returncode == 0, decoded_json.stderr
        assert '"kind": "control_command"' in decoded_json.stdout
        assert '"name": "OEM"' in decoded_json.stdout
        assert '"body_kind": "oem_envelope"' in decoded_json.stdout
        assert '"raw_body_hex": "deadbeef"' in decoded_json.stdout

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        assert decoded_human.returncode == 0, decoded_human.stderr
        assert "Control Command: OEM" in decoded_human.stdout
        assert "IANA Enterprise Number: 1122867 (0x112233)" in decoded_human.stdout
        assert "Raw Body: deadbeef" in decoded_human.stdout

def _get_version_id_response():
    return GetVersionIdResponse(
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


def _run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ncsi_codec", *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
