import subprocess
import sys
import unittest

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


class PayloadDescriptorTests(unittest.TestCase):
    def test_lifecycle_empty_command_descriptors_own_empty_body_behavior(self):
        examples = (
            (ClearInitialStateCommand, "Clear Initial State", "clear-initial-state"),
            (DeselectPackageCommand, "Deselect Package", "deselect-package"),
            (EnableChannelCommand, "Enable Channel", "enable-channel"),
        )

        for model, name, cli_name in examples:
            with self.subTest(model=model.__name__):
                descriptor = descriptor_for_model(model)
                command = model(PackageId(1), ChannelId(2), InstanceId(42))

                self.assertEqual(descriptor.name, name)
                self.assertEqual(descriptor.cli_name, cli_name)
                self.assertEqual(descriptor.body_length, 0)
                self.assertEqual(descriptor.body_fields, ())
                self.assertEqual(descriptor.encode_parameters, ())
                self.assertEqual(descriptor.encode_body(command), b"")
                self.assertEqual(
                    descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b""),
                    command,
                )
                with self.assertRaises(ValidationError):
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

        self.assertEqual(descriptor.name, "Disable Channel")
        self.assertEqual(descriptor.cli_name, "disable-channel-response")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("response_code", 2, False), ("reason_code", 2, False)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--response-code", "--reason-code"),
        )
        self.assertEqual(descriptor.encode_body(response), b"\x00\x01\x00\x02")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x01\x00\x02"),
            response,
        )

        diagnostics = []
        self.assertEqual(
            descriptor.decode_body(
                response.package_id,
                response.channel_id,
                response.instance_id,
                b"\x00\x01\x00\x02\xff",
                strict=False,
                diagnostics=diagnostics,
            ),
            response,
        )
        self.assertEqual(diagnostics, ["invalid known body length"])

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

        with self.assertRaises(ValidationError):
            decode_payload(malformed_command)
        with self.assertRaises(ValidationError):
            decode_payload(malformed_response)

        decoded_command = decode_payload(malformed_command, strict=False)
        decoded_response = decode_payload(malformed_response, strict=False)

        self.assertIsInstance(decoded_command.payload, ClearInitialStateCommand)
        self.assertEqual(decoded_command.diagnostics, ("invalid known body length",))
        self.assertIsInstance(decoded_response.payload, DisableChannelResponse)
        self.assertEqual(decoded_response.payload.response_result, ResponseResult(code=1, reason=2))
        self.assertEqual(decoded_response.diagnostics, ("invalid known body length",))

    def test_get_version_id_descriptors_expose_wire_body_and_cli_metadata(self):
        command = descriptor_for_model(GetVersionIdCommand)
        response = descriptor_for_model(GetVersionIdResponse)

        self.assertEqual(command.name, "Get Version ID")
        self.assertEqual(command.cli_name, "get-version-id")
        self.assertEqual(command.body_length, 0)
        self.assertEqual(command.body_fields, ())
        self.assertEqual(command.encode_parameters, ())

        self.assertEqual(response.name, "Get Version ID")
        self.assertEqual(response.cli_name, "get-version-id-response")
        self.assertEqual(response.body_length, 40)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in response.body_fields),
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
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in response.encode_parameters),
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
            ),
        )

    def test_get_version_id_response_descriptor_owns_body_validation_and_round_trip(self):
        descriptor = descriptor_for_model(GetVersionIdResponse)
        response = _get_version_id_response()

        body = descriptor.encode_body(response)

        self.assertEqual(
            body.hex(),
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef000000157",
        )
        self.assertEqual(descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body), response)

        with self.assertRaises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, body[:-4])
        with self.assertRaises(ValidationError):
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

        with self.assertRaises(ValidationError):
            decode_payload(bytes(malformed))

        decoded = decode_payload(bytes(malformed), strict=False)

        self.assertEqual(decoded.payload, response)
        self.assertEqual(decoded.diagnostics, ("invalid checksum", "reserved response fields"))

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

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(
            encoded.stdout.strip(),
            "0001002a952200280000000000000000"
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef000000157fffcbcfc",
        )

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"name": "Get Version ID"', decoded_json.stdout)
        self.assertIn('"firmware_name_hex": "66772d312e30"', decoded_json.stdout)

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Control Response: Get Version ID", decoded_human.stdout)
        self.assertIn("Firmware Name: fw-1.0", decoded_human.stdout)

    def test_set_link_command_descriptor_owns_fixed_body_and_cli_metadata(self):
        descriptor = descriptor_for_model(SetLinkCommand)
        command = SetLinkCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_mode=1,
            oem_link_mode=2,
        )

        self.assertEqual(descriptor.name, "Set Link")
        self.assertEqual(descriptor.cli_name, "set-link")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("link_mode", 4, False), ("oem_link_mode", 4, False)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--link-mode", "--oem-link-mode"),
        )
        self.assertEqual(descriptor.encode_body(command), b"\x00\x00\x00\x01\x00\x00\x00\x02")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )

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
            with self.subTest(model=model.__name__):
                descriptor = descriptor_for_model(model)
                command = model(PackageId(1), ChannelId(2), InstanceId(42))

                self.assertEqual(descriptor.name, name)
                self.assertEqual(descriptor.cli_name, cli_name)
                self.assertEqual(descriptor.body_length, 0)
                self.assertEqual(descriptor.body_fields, ())
                self.assertEqual(descriptor.encode_parameters, ())
                self.assertEqual(descriptor.encode_body(command), b"")
                self.assertEqual(
                    descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, b""),
                    command,
                )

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

        self.assertEqual(descriptor.name, "Get Link Status")
        self.assertEqual(descriptor.cli_name, "get-link-status-response")
        self.assertEqual(descriptor.body_length, 16)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (
                ("response_code", 2, False),
                ("reason_code", 2, False),
                ("link_status", 4, False),
                ("other_indications", 4, False),
                ("oem_link_status", 4, False),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--link-status", "--other-indications", "--oem-link-status"),
        )
        self.assertEqual(descriptor.encode_body(response).hex(), "00000000800000014000000012345678")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)),
            response,
        )
        self.assertEqual(
            descriptor.to_json(response)["link_status"],
            {"raw": 0x80000001, "known_flags": ["link_up"], "unknown_mask": 0x80000000},
        )
        self.assertIn("Known Link Status Flags: link_up", descriptor.human_body_lines(response))
        self.assertEqual(
            tuple((field.name, field.presentation) for field in descriptor.payload_fields),
            (
                ("link_status", "bitfield"),
                ("other_indications", "hex"),
                ("oem_link_status", "hex"),
            ),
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

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(
            encoded.stdout.strip(),
            "0001002a8a220010000000000000000000000000800000014000000012345678fffe4cf6",
        )

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"link_status": {"known_flags": ["link_up"], "raw": 2147483649, "unknown_mask": 2147483648}', decoded_json.stdout)

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Known Link Status Flags: link_up", decoded_human.stdout)
        self.assertIn("Unknown Link Status Mask: 0x80000000", decoded_human.stdout)

    def test_link_status_change_aen_descriptor_preserves_semantic_bitfield_presentation(self):
        descriptor = descriptor_for_model(LinkStatusChangeAen)
        aen = LinkStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_status=LinkStatusFlags(0x80000001),
            oem_link_status=0x11223344,
        )

        self.assertEqual(descriptor.name, "Link Status Change")
        self.assertEqual(descriptor.cli_name, "link-status-change-aen")
        self.assertEqual(descriptor.body_length, 12)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (
                ("reserved", 3, True),
                ("aen_type", 1, False),
                ("link_status", 4, False),
                ("oem_link_status", 4, False),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--link-status", "--oem-link-status"),
        )
        self.assertEqual(descriptor.encode_body(aen).hex(), "000000008000000111223344")
        self.assertEqual(
            descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)),
            aen,
        )
        self.assertEqual(
            descriptor.to_json(aen)["link_status"],
            {"raw": 0x80000001, "known_flags": ["link_up"], "unknown_mask": 0x80000000},
        )
        self.assertIn("Known Link Status Flags: link_up", descriptor.human_body_lines(aen))

    def test_configuration_required_aen_descriptor_owns_empty_event_body(self):
        descriptor = descriptor_for_model(ConfigurationRequiredAen)
        aen = ConfigurationRequiredAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        self.assertEqual(descriptor.name, "Configuration Required")
        self.assertEqual(descriptor.cli_name, "configuration-required-aen")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("reserved", 3, True), ("aen_type", 1, False)),
        )
        self.assertEqual(descriptor.encode_parameters, ())
        self.assertEqual(descriptor.encode_body(aen).hex(), "00000001")
        self.assertEqual(
            descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)),
            aen,
        )
        self.assertEqual(descriptor.to_json(aen)["aen_type"], 1)
        self.assertIn("AEN Type: 1", descriptor.human_body_lines(aen))

    def test_host_driver_status_change_aen_descriptor_preserves_semantic_bitfield_presentation(self):
        descriptor = descriptor_for_model(HostNetworkControllerDriverStatusChangeAen)
        aen = HostNetworkControllerDriverStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            host_driver_status=HostDriverStatusFlags(0x80000001),
        )

        self.assertEqual(descriptor.name, "Host Network Controller Driver Status Change")
        self.assertEqual(descriptor.cli_name, "host-driver-status-change-aen")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (
                ("reserved", 3, True),
                ("aen_type", 1, False),
                ("host_driver_status", 4, False),
            ),
        )
        self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--host-driver-status",))
        self.assertEqual(descriptor.encode_body(aen).hex(), "0000000280000001")
        self.assertEqual(
            descriptor.decode_body(aen.package_id, aen.channel_id, aen.instance_id, descriptor.encode_body(aen)),
            aen,
        )
        self.assertEqual(
            descriptor.to_json(aen)["host_driver_status"],
            {"raw": 0x80000001, "known_flags": ["host_driver_ready"], "unknown_mask": 0x80000000},
        )
        self.assertIn("Known Host Driver Status Flags: host_driver_ready", descriptor.human_body_lines(aen))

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

        self.assertEqual(descriptor.name, "Set VLAN Filter")
        self.assertEqual(descriptor.cli_name, "set-vlan-filter")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (
                ("reserved", 2, True),
                ("vlan_id", 2, False),
                ("reserved", 2, True),
                ("filter_index", 1, False),
                ("enable", 1, False),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--vlan-id", "--filter-index", "--enable"),
        )
        self.assertEqual(descriptor.encode_body(command).hex(), "0000123400000501")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )

    def test_enable_vlan_command_descriptor_owns_reserved_wire_fields(self):
        descriptor = descriptor_for_model(EnableVlanCommand)
        command = EnableVlanCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3)

        self.assertEqual(descriptor.name, "Enable VLAN")
        self.assertEqual(descriptor.cli_name, "enable-vlan")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("reserved", 3, True), ("mode", 1, False)),
        )
        self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--mode",))
        self.assertEqual(descriptor.encode_body(command), b"\x00\x00\x00\x03")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )

    def test_flow_control_command_descriptor_owns_reserved_wire_fields(self):
        descriptor = descriptor_for_model(SetNcsiFlowControlCommand)
        command = SetNcsiFlowControlCommand(PackageId(1), ChannelId(2), InstanceId(42), mode=3)

        self.assertEqual(descriptor.name, "Set NC-SI Flow Control")
        self.assertEqual(descriptor.cli_name, "set-ncsi-flow-control")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("reserved", 3, True), ("mode", 1, False)),
        )
        self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--mode",))
        self.assertEqual(descriptor.encode_body(command), b"\x00\x00\x00\x03")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )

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

        self.assertEqual(descriptor.name, "Set MAC Address")
        self.assertEqual(descriptor.cli_name, "set-mac-address")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (
                ("mac_address", 6, False),
                ("mac_address_index", 1, False),
                ("address_type_and_operation", 1, False),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--mac-address", "--mac-address-index", "--address-type-and-operation"),
        )
        self.assertEqual(descriptor.encode_body(command).hex(), "0a0b0c0d0e0f0501")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )
        self.assertEqual(descriptor.to_json(command)["mac_address_hex"], "0a0b0c0d0e0f")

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
            with self.subTest(command=type(command).__name__):
                descriptor = descriptor_for_model(type(command))

                self.assertEqual(descriptor.name, name)
                self.assertEqual(descriptor.cli_name, cli_name)
                self.assertEqual(descriptor.body_length, 4)
                self.assertEqual(
                    tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
                    (("mode", 4, False),),
                )
                self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--mode",))
                self.assertEqual(descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)), command)
                self.assertEqual(descriptor.to_json(command)["mode"], command.mode)
                self.assertIn(human_line, descriptor.human_body_lines(command))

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
            with self.subTest(command=model.__name__):
                descriptor = descriptor_for_model(model)
                self.assertEqual(descriptor.name, name)
                self.assertEqual(descriptor.cli_name, cli_name)
                self.assertEqual(descriptor.body_length, 0)
                self.assertEqual(descriptor.body_fields, ())
                self.assertEqual(descriptor.encode_parameters, ())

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
            with self.subTest(response=model.__name__):
                descriptor = descriptor_for_model(model)
                self.assertEqual(descriptor.body_length, body_length)
                self.assertEqual(
                    tuple((field.name, field.width, field.label) for field in descriptor.body_fields[2:]),
                    counters,
                )
                self.assertEqual(
                    tuple(parameter.option for parameter in descriptor.encode_parameters[2:]),
                    tuple("--" + field.replace("_", "-") for field, _width, _label in counters),
                )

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

        self.assertEqual(descriptor.name, "Get Parameters")
        self.assertEqual(descriptor.cli_name, "get-parameters-response")
        self.assertEqual(descriptor.body_length, 32)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields),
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
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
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
            ),
        )
        self.assertEqual(
            descriptor.encode_body(response).hex(),
            "00000000020000a5020000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f"
            "1a1b1c1d1e1f12345678",
        )

    def test_get_parameters_response_descriptor_validates_observed_count_fields_on_decode(self):
        descriptor = descriptor_for_model(GetParametersResponse)
        body = bytes.fromhex(
            "00000000020000a5010000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f1234"
        )

        with self.assertRaises(ValidationError):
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

        self.assertEqual(diagnostics, ["list count fields do not match body length"])
        self.assertEqual(decoded.mac_address_count, 1)
        self.assertEqual(decoded.vlan_tag_count, 0)
        self.assertEqual(decoded.mac_addresses, (b"\x0a\x0b\x0c\x0d\x0e\x0f",))
        self.assertEqual(decoded.vlan_tags, ())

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

        self.assertEqual(descriptor.name, "Get MC MAC Address")
        self.assertEqual(descriptor.cli_name, "get-mc-mac-address-response")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields),
            (
                ("response_code", 2, False, False),
                ("reason_code", 2, False, False),
                ("address_count", 1, False, False),
                ("reserved", 3, True, False),
                ("mac_addresses", 6, False, True),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--mac-address",),
        )
        self.assertEqual(
            descriptor.encode_body(response).hex(),
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1f",
        )

    def test_get_mc_mac_address_response_descriptor_validates_observed_count_field_on_decode(self):
        descriptor = descriptor_for_model(GetMcMacAddressResponse)
        body = bytes.fromhex("00000000020000000a0b0c0d0e0f")

        with self.assertRaises(ValidationError):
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

        self.assertEqual(diagnostics, ["list count fields do not match body length"])
        self.assertEqual(decoded.mac_addresses, (b"\x0a\x0b\x0c\x0d\x0e\x0f",))

    def test_payload_field_count_tracer_does_not_expose_derivable_count_field(self):
        response = GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
        )

        self.assertFalse(hasattr(response, "address_count"))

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

        self.assertEqual(
            encoded.hex(),
            "0001002ad82200140000000000000000"
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21",
        )
        self.assertEqual(decode_payload(encoded).payload, response)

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

        with self.assertRaises(ValidationError):
            decode_payload(reserved_nonzero)
        with self.assertRaises(ValidationError):
            decode_payload(count_mismatch)

        decoded_reserved = decode_payload(reserved_nonzero, strict=False)
        decoded_count = decode_payload(count_mismatch, strict=False)

        self.assertEqual(decoded_reserved.diagnostics, ("reserved response fields",))
        self.assertEqual(decoded_count.diagnostics, ("list count fields do not match body length",))

    def test_payload_field_tracer_derives_get_package_status_response_behavior(self):
        descriptor = descriptor_for_model(GetPackageStatusResponse)
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            hardware_arbitration_status=0x11223344,
        )

        self.assertEqual(
            tuple((field.name, field.width, field.presentation) for field in descriptor.payload_fields),
            (("hardware_arbitration_status", 4, "hex"),),
        )
        self.assertEqual(descriptor.encode_body(response).hex(), "0000000011223344")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)),
            response,
        )
        self.assertEqual(
            descriptor.to_json(response),
            {
                "kind": "control_response",
                "name": "Get Package Status",
                "response_result": {"code": 0, "reason": 0},
                "hardware_arbitration_status": 0x11223344,
            },
        )
        self.assertIn("Hardware Arbitration Status: 0x11223344", descriptor.human_body_lines(response))

    def test_payload_field_tracer_round_trips_get_package_status_response_through_codec(self):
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

    def test_payload_field_response_result_is_descriptor_owned_for_encoding(self):
        response = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration_status=0x11223344,
        )

        encoded = encode_payload(response)

        self.assertEqual(encoded.hex(), "0001002a9b22000800000000000000000000000011223344ffff2045")

    def test_payload_field_response_result_is_descriptor_owned_for_decoding(self):
        expected = GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration_status=0x11223344,
        )

        decoded = decode_payload(bytes.fromhex("0001002a9b22000800000000000000000001000211223344ffff2042"))

        self.assertEqual(decoded.payload, expected)
        self.assertEqual(decoded.response_result, ResponseResult(code=1, reason=2))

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

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(encoded.stdout.strip(), "0001002a9b22000800000000000000000000000011223344ffff2045")

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"hardware_arbitration_status": 287454020', decoded_json.stdout)

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Hardware Arbitration Status: 0x11223344", decoded_human.stdout)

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

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(encoded.stdout.strip(), "0001002a9b22000800000000000000000000000011223344ffff2045")

        decoded_json = _run_cli(
            "decode",
            "--hex",
            "0001002a9b22000800000000000000000001000211223344ffff2042",
            "--json",
        )
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"response_result": {"code": 1, "reason": 2}', decoded_json.stdout)

        decoded_human = _run_cli(
            "decode",
            "--hex",
            "0001002a9b22000800000000000000000001000211223344ffff2042",
        )
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Response Code: 1", decoded_human.stdout)
        self.assertIn("Reason Code: 2", decoded_human.stdout)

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

        with self.assertRaises(ValidationError):
            decode_payload(malformed)

        decoded = decode_payload(malformed, strict=False)

        self.assertIsInstance(decoded.payload, RawPayload)
        self.assertEqual(decoded.payload.response_result, None)
        self.assertEqual(decoded.response_result, None)
        self.assertEqual(decoded.diagnostics, ("invalid known body length",))

    def test_opaque_standard_body_command_descriptor_preserves_nested_bytes(self):
        descriptor = descriptor_for_model(PldmRequestOverNcsiOverRbtCommand)
        command = PldmRequestOverNcsiOverRbtCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=bytes.fromhex("80010203deadbe"),
        )

        self.assertEqual(descriptor.name, "PLDM Request over NC-SI over RBT")
        self.assertEqual(descriptor.cli_name, "pldm-request-over-ncsi-over-rbt")
        self.assertEqual(descriptor.body_length, 0)
        self.assertEqual(
            tuple((field.name, field.width, field.repeated) for field in descriptor.body_fields),
            (("opaque_body", 1, True),),
        )
        self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--opaque-body",))
        self.assertEqual(descriptor.encode_body(command).hex(), "80010203deadbe")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )
        self.assertEqual(descriptor.to_json(command)["opaque_body_hex"], "80010203deadbe")
        self.assertIn("Opaque Standard Body: 80010203deadbe", descriptor.human_body_lines(command))

        with self.assertRaises(ValidationError):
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

        self.assertEqual(descriptor.name, "PLDM Request over NC-SI over RBT")
        self.assertEqual(descriptor.cli_name, "pldm-request-over-ncsi-over-rbt-response")
        self.assertEqual(descriptor.body_length, 4)
        self.assertEqual(
            tuple((field.name, field.width, field.repeated) for field in descriptor.body_fields),
            (("response_code", 2, False), ("reason_code", 2, False), ("opaque_body", 1, True)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--response-code", "--reason-code", "--opaque-body"),
        )
        self.assertEqual(descriptor.encode_body(response).hex(), "000000008001020300cafeba")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)),
            response,
        )
        self.assertEqual(descriptor.to_json(response)["opaque_body_hex"], "8001020300cafeba")
        self.assertIn("Opaque Standard Body: 8001020300cafeba", descriptor.human_body_lines(response))

        with self.assertRaises(ValidationError):
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, b"\x00\x00\x00")
        with self.assertRaises(ValidationError):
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

        self.assertEqual(descriptor.name, "Query Pending NC PLDM Request")
        self.assertEqual(descriptor.cli_name, "query-pending-nc-pldm-request-response")
        self.assertEqual(descriptor.encode_body(empty_response).hex(), "00000000")
        self.assertEqual(
            descriptor.decode_body(
                empty_response.package_id,
                empty_response.channel_id,
                empty_response.instance_id,
                descriptor.encode_body(empty_response),
            ),
            empty_response,
        )
        self.assertEqual(descriptor.encode_body(non_empty_response).hex(), "000000008001020300cafeba")
        self.assertEqual(
            descriptor.decode_body(
                non_empty_response.package_id,
                non_empty_response.channel_id,
                non_empty_response.instance_id,
                descriptor.encode_body(non_empty_response),
            ),
            non_empty_response,
        )

    def test_send_nc_pldm_reply_command_descriptor_preserves_opaque_standard_body(self):
        descriptor = descriptor_for_model(SendNcPldmReplyCommand)
        command = SendNcPldmReplyCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=bytes.fromhex("8001020300cafeba"),
        )

        self.assertEqual(descriptor.name, "Send NC PLDM Reply")
        self.assertEqual(descriptor.cli_name, "send-nc-pldm-reply")
        self.assertEqual(tuple(parameter.option for parameter in descriptor.encode_parameters), ("--opaque-body",))
        self.assertEqual(descriptor.encode_body(command).hex(), "8001020300cafeba")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )
        self.assertEqual(descriptor.to_json(command)["opaque_body_hex"], "8001020300cafeba")

    def test_send_nc_pldm_reply_response_descriptor_owns_reserved_flag_validation(self):
        descriptor = descriptor_for_model(SendNcPldmReplyResponse)
        response = SendNcPldmReplyResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            pending_request=1,
        )

        self.assertEqual(descriptor.name, "Send NC PLDM Reply")
        self.assertEqual(descriptor.cli_name, "send-nc-pldm-reply-response")
        self.assertEqual(descriptor.body_length, 8)
        self.assertEqual(
            tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields),
            (("response_code", 2, False), ("reason_code", 2, False), ("reserved", 3, True), ("pending_request", 1, False)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--response-code", "--reason-code", "--pending-request"),
        )
        self.assertEqual(descriptor.encode_body(response).hex(), "0000000000000001")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)),
            response,
        )
        self.assertEqual(descriptor.to_json(response)["pending_request"], 1)
        self.assertIn("Pending Request: 1", descriptor.human_body_lines(response))

        with self.assertRaises(ValidationError):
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
        self.assertEqual(decoded, response)
        self.assertEqual(diagnostics, ["reserved response fields"])

    def test_oem_control_command_descriptor_models_envelope_and_preserves_raw_body(self):
        descriptor = descriptor_for_model(OemControlCommand)
        command = OemControlCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xde\xad\xbe\xef",
        )

        self.assertEqual(descriptor.name, "OEM")
        self.assertEqual(descriptor.cli_name, "oem-command")
        self.assertEqual(
            tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields),
            (("reserved", 1, True, False), ("iana_enterprise_number", 3, False, False), ("raw_body", 1, False, True)),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--iana-enterprise-number", "--raw-body"),
        )
        self.assertEqual(descriptor.encode_body(command).hex(), "00112233deadbeef")
        self.assertEqual(
            descriptor.decode_body(command.package_id, command.channel_id, command.instance_id, descriptor.encode_body(command)),
            command,
        )
        self.assertEqual(descriptor.to_json(command)["iana_enterprise_number"], {"value": 0x112233, "hex": "0x112233"})
        self.assertEqual(descriptor.to_json(command)["raw_body_hex"], "deadbeef")
        self.assertIn("Raw Body: deadbeef", descriptor.human_body_lines(command))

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

        self.assertEqual(descriptor.name, "OEM")
        self.assertEqual(descriptor.cli_name, "oem-response")
        self.assertEqual(
            tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields),
            (
                ("response_code", 2, False, False),
                ("reason_code", 2, False, False),
                ("reserved", 1, True, False),
                ("iana_enterprise_number", 3, False, False),
                ("raw_body", 1, False, True),
            ),
        )
        self.assertEqual(
            tuple(parameter.option for parameter in descriptor.encode_parameters),
            ("--response-code", "--reason-code", "--iana-enterprise-number", "--raw-body"),
        )
        self.assertEqual(descriptor.encode_body(response).hex(), "0001000200112233cafebabe")
        self.assertEqual(
            descriptor.decode_body(response.package_id, response.channel_id, response.instance_id, descriptor.encode_body(response)),
            response,
        )
        self.assertEqual(descriptor.to_json(response)["iana_enterprise_number"], {"value": 0x112233, "hex": "0x112233"})
        self.assertEqual(descriptor.to_json(response)["raw_body_hex"], "cafebabe")
        self.assertIn("Response Code: 1", descriptor.human_body_lines(response))
        self.assertIn("Raw Body: cafebabe", descriptor.human_body_lines(response))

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

        self.assertEqual(encoded.returncode, 0, encoded.stderr)
        self.assertEqual(encoded.stdout.strip(), "0001002a50220008000000000000000000112233deadbeeffffdefcb")

        decoded_json = _run_cli("decode", "--hex", encoded.stdout.strip(), "--json")
        self.assertEqual(decoded_json.returncode, 0, decoded_json.stderr)
        self.assertIn('"kind": "control_command"', decoded_json.stdout)
        self.assertIn('"name": "OEM"', decoded_json.stdout)
        self.assertIn('"body_kind": "oem_envelope"', decoded_json.stdout)
        self.assertIn('"raw_body_hex": "deadbeef"', decoded_json.stdout)

        decoded_human = _run_cli("decode", "--hex", encoded.stdout.strip())
        self.assertEqual(decoded_human.returncode, 0, decoded_human.stderr)
        self.assertIn("Control Command: OEM", decoded_human.stdout)
        self.assertIn("IANA Enterprise Number: 1122867 (0x112233)", decoded_human.stdout)
        self.assertIn("Raw Body: deadbeef", decoded_human.stdout)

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


if __name__ == "__main__":
    unittest.main()
