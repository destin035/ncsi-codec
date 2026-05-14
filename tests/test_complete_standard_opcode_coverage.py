import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptor_for_model, descriptor_for_model_or_none
from ncsi_codec.models import (
    AenEnableCommand,
    AenEnableResponse,
    AenModeFlags,
    ClearInitialStateCommand,
    ClearInitialStateResponse,
    ConfigurationRequiredAen,
    DeselectPackageCommand,
    DeselectPackageResponse,
    DisableBroadcastFilteringCommand,
    DisableBroadcastFilteringResponse,
    DisableChannelCommand,
    DisableChannelNetworkTxCommand,
    DisableChannelNetworkTxResponse,
    DisableChannelResponse,
    DisableGlobalMulticastFilteringCommand,
    DisableGlobalMulticastFilteringResponse,
    DisableVlanCommand,
    DisableVlanResponse,
    EnableBroadcastFilteringCommand,
    EnableBroadcastFilteringResponse,
    EnableChannelCommand,
    EnableChannelNetworkTxCommand,
    EnableChannelNetworkTxResponse,
    EnableChannelResponse,
    EnableGlobalMulticastFilteringCommand,
    EnableGlobalMulticastFilteringResponse,
    EnableVlanCommand,
    EnableVlanResponse,
    GetCapabilitiesCommand,
    GetCapabilitiesResponse,
    GetControllerPacketStatisticsCommand,
    GetControllerPacketStatisticsResponse,
    GetLinkStatusCommand,
    GetLinkStatusResponse,
    GetMcMacAddressCommand,
    GetMcMacAddressResponse,
    GetNcsiPassThroughStatisticsCommand,
    GetNcsiPassThroughStatisticsResponse,
    GetNcsiStatisticsCommand,
    GetNcsiStatisticsResponse,
    GetPackageStatusCommand,
    GetPackageStatusResponse,
    GetPackageUuidCommand,
    GetPackageUuidResponse,
    GetParametersCommand,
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
    QueryPendingNcPldmRequestCommand,
    QueryPendingNcPldmRequestResponse,
    RawPayload,
    ResetChannelCommand,
    ResetChannelResponse,
    ResponseResult,
    SelectPackageCommand,
    SelectPackageResponse,
    SendNcPldmReplyCommand,
    SendNcPldmReplyResponse,
    SetLinkCommand,
    SetLinkResponse,
    SetMacAddressCommand,
    SetMacAddressResponse,
    SetNcsiFlowControlCommand,
    SetNcsiFlowControlResponse,
    SetVlanFilterCommand,
    SetVlanFilterResponse,
)


class CompleteStandardOpcodeCoverageTests(unittest.TestCase):
    def test_standard_command_opcodes_decode_as_modeled_payloads(self):
        for opcode, payload in _standard_command_examples():
            with self.subTest(opcode="0x%02x" % opcode, model=type(payload).__name__):
                encoded = encode_payload(payload)
                decoded = decode_payload(encoded)

                self.assertEqual(encoded[4], opcode)
                self.assertEqual(decoded.payload, payload)
                self.assertNotIsInstance(decoded.payload, RawPayload)

    def test_standard_response_opcodes_decode_as_modeled_payloads(self):
        for opcode, payload in _standard_response_examples():
            with self.subTest(opcode="0x%02x" % opcode, model=type(payload).__name__):
                encoded = encode_payload(payload)
                decoded = decode_payload(encoded)

                self.assertEqual(encoded[4], opcode)
                self.assertEqual(decoded.payload, payload)
                self.assertNotIsInstance(decoded.payload, RawPayload)

    def test_strongly_modeled_payloads_all_have_payload_descriptors(self):
        examples = (
            *tuple(payload for _opcode, payload in _standard_command_examples()),
            *tuple(payload for _opcode, payload in _standard_response_examples()),
            *tuple(payload for payload, _name in _modeled_aen_examples()),
        )

        for payload in examples:
            with self.subTest(model=type(payload).__name__):
                self.assertIsNotNone(descriptor_for_model_or_none(type(payload)))

    def test_migrated_ordinary_payloads_use_payload_fields(self):
        expected = (
            EnableVlanCommand,
            ConfigurationRequiredAen,
            GetLinkStatusResponse,
            GetMcMacAddressResponse,
            GetPackageStatusResponse,
        )

        for model in expected:
            with self.subTest(model=model.__name__):
                self.assertTrue(descriptor_for_model(model).payload_fields)

    def test_unknown_future_payloads_still_decode_as_raw_body_when_wire_valid(self):
        examples = (
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0x5E,
                name="Unknown Control Command",
                raw_body=b"\xde\xad\xbe\xef",
            ),
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xDE,
                name="Unknown Control Response",
                response_result=ResponseResult(1, 2),
                raw_body=b"\xde\xad\xbe\xef",
            ),
            RawPayload(
                package_id=PackageId(1),
                channel_id=ChannelId(2),
                instance_id=InstanceId(42),
                packet_type=0xFF,
                name="Unknown AEN",
                aen_type=0x7E,
                raw_body=b"\xde\xad\xbe\xef",
            ),
        )
        for payload in examples:
            with self.subTest(packet_type="0x%02x" % payload.packet_type):
                encoded = encode_payload(payload)
                decoded = decode_payload(encoded)

                self.assertEqual(decoded.payload, payload)
                self.assertIsInstance(decoded.payload, RawPayload)

    def test_get_version_id_command_and_response_have_payload_descriptors(self):
        self.assertEqual(descriptor_for_model(GetVersionIdCommand).name, "Get Version ID")
        self.assertEqual(descriptor_for_model(GetVersionIdResponse).name, "Get Version ID")

    def test_lifecycle_and_simple_response_payloads_have_payload_descriptors(self):
        expected = (
            (ClearInitialStateCommand, "Clear Initial State"),
            (DeselectPackageCommand, "Deselect Package"),
            (EnableChannelCommand, "Enable Channel"),
            (ClearInitialStateResponse, "Clear Initial State"),
            (SelectPackageResponse, "Select Package"),
            (DeselectPackageResponse, "Deselect Package"),
            (EnableChannelResponse, "Enable Channel"),
            (DisableChannelResponse, "Disable Channel"),
            (ResetChannelResponse, "Reset Channel"),
            (EnableChannelNetworkTxResponse, "Enable Channel Network TX"),
            (DisableChannelNetworkTxResponse, "Disable Channel Network TX"),
            (AenEnableResponse, "AEN Enable"),
            (SetLinkResponse, "Set Link"),
            (SetVlanFilterResponse, "Set VLAN Filter"),
            (EnableVlanResponse, "Enable VLAN"),
            (DisableVlanResponse, "Disable VLAN"),
            (SetMacAddressResponse, "Set MAC Address"),
            (EnableBroadcastFilteringResponse, "Enable Broadcast Filtering"),
            (DisableBroadcastFilteringResponse, "Disable Broadcast Filtering"),
            (EnableGlobalMulticastFilteringResponse, "Enable Global Multicast Filtering"),
            (DisableGlobalMulticastFilteringResponse, "Disable Global Multicast Filtering"),
            (SetNcsiFlowControlResponse, "Set NC-SI Flow Control"),
        )

        for model, name in expected:
            with self.subTest(model=model.__name__):
                self.assertEqual(descriptor_for_model(model).name, name)

    def test_configuration_payloads_have_payload_descriptors(self):
        expected = (
            (SetLinkCommand, "Set Link"),
            (GetLinkStatusCommand, "Get Link Status"),
            (GetLinkStatusResponse, "Get Link Status"),
            (SetVlanFilterCommand, "Set VLAN Filter"),
            (EnableVlanCommand, "Enable VLAN"),
            (DisableVlanCommand, "Disable VLAN"),
            (SetMacAddressCommand, "Set MAC Address"),
            (EnableBroadcastFilteringCommand, "Enable Broadcast Filtering"),
            (DisableBroadcastFilteringCommand, "Disable Broadcast Filtering"),
            (EnableGlobalMulticastFilteringCommand, "Enable Global Multicast Filtering"),
            (DisableGlobalMulticastFilteringCommand, "Disable Global Multicast Filtering"),
            (SetNcsiFlowControlCommand, "Set NC-SI Flow Control"),
        )

        for model, name in expected:
            with self.subTest(model=model.__name__):
                self.assertEqual(descriptor_for_model(model).name, name)

    def test_opaque_standard_body_payloads_have_payload_descriptors(self):
        expected = (
            (PldmRequestOverNcsiOverRbtCommand, "PLDM Request over NC-SI over RBT"),
            (PldmRequestOverNcsiOverRbtResponse, "PLDM Request over NC-SI over RBT"),
            (QueryPendingNcPldmRequestResponse, "Query Pending NC PLDM Request"),
            (SendNcPldmReplyCommand, "Send NC PLDM Reply"),
            (SendNcPldmReplyResponse, "Send NC PLDM Reply"),
        )

        for model, name in expected:
            with self.subTest(model=model.__name__):
                self.assertEqual(descriptor_for_model(model).name, name)

    def test_oem_payloads_have_payload_descriptors(self):
        expected = (
            (OemControlCommand, "OEM"),
            (OemControlResponse, "OEM"),
        )

        for model, name in expected:
            with self.subTest(model=model.__name__):
                self.assertEqual(descriptor_for_model(model).name, name)

    def test_modeled_aens_have_payload_descriptors_and_unknown_aens_remain_raw(self):
        for payload, name in _modeled_aen_examples():
            with self.subTest(model=type(payload).__name__):
                encoded = encode_payload(payload)
                decoded = decode_payload(encoded)

                self.assertEqual(descriptor_for_model(type(payload)).name, name)
                self.assertEqual(encoded[4], 0xFF)
                self.assertEqual(decoded.payload, payload)
                self.assertNotIsInstance(decoded.payload, RawPayload)

        unknown = RawPayload(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            packet_type=0xFF,
            name="Unknown AEN",
            aen_type=0x7E,
            raw_body=b"\xde\xad\xbe\xef",
        )

        self.assertEqual(decode_payload(encode_payload(unknown)).payload, unknown)


def _standard_command_examples():
    ids = _ids()
    return (
        (0x00, ClearInitialStateCommand(*ids)),
        (0x01, SelectPackageCommand(*ids, hardware_arbitration=1)),
        (0x02, DeselectPackageCommand(*ids)),
        (0x03, EnableChannelCommand(*ids)),
        (0x04, DisableChannelCommand(*ids, allow_link_down=1)),
        (0x05, ResetChannelCommand(*ids)),
        (0x06, EnableChannelNetworkTxCommand(*ids)),
        (0x07, DisableChannelNetworkTxCommand(*ids)),
        (0x08, AenEnableCommand(*ids, mc_id=5, mode=AenModeFlags(0x80000007))),
        (0x09, SetLinkCommand(*ids, link_mode=1, oem_link_mode=2)),
        (0x0A, GetLinkStatusCommand(*ids)),
        (0x0B, SetVlanFilterCommand(*ids, vlan_id=0x1234, filter_index=5, enable=1)),
        (0x0C, EnableVlanCommand(*ids, mode=3)),
        (0x0D, DisableVlanCommand(*ids)),
        (0x0E, SetMacAddressCommand(*ids, mac_address=b"\x0a\x0b\x0c\x0d\x0e\x0f", mac_address_index=5, address_type_and_operation=1)),
        (0x10, EnableBroadcastFilteringCommand(*ids, mode=0x11223344)),
        (0x11, DisableBroadcastFilteringCommand(*ids)),
        (0x12, EnableGlobalMulticastFilteringCommand(*ids, mode=0x55667788)),
        (0x13, DisableGlobalMulticastFilteringCommand(*ids)),
        (0x14, SetNcsiFlowControlCommand(*ids, mode=3)),
        (0x15, GetVersionIdCommand(*ids)),
        (0x16, GetCapabilitiesCommand(*ids)),
        (0x17, GetParametersCommand(*ids)),
        (0x18, GetControllerPacketStatisticsCommand(*ids)),
        (0x19, GetNcsiStatisticsCommand(*ids)),
        (0x1A, GetNcsiPassThroughStatisticsCommand(*ids)),
        (0x1B, GetPackageStatusCommand(*ids)),
        (0x50, OemControlCommand(*ids, iana_enterprise_number=IanaEnterpriseNumber(0x112233), raw_body=b"\xde\xad\xbe\xef")),
        (0x51, PldmRequestOverNcsiOverRbtCommand(*ids, opaque_body=bytes.fromhex("80010203deadbe"))),
        (0x52, GetPackageUuidCommand(*ids)),
        (0x56, QueryPendingNcPldmRequestCommand(*ids)),
        (0x57, SendNcPldmReplyCommand(*ids, opaque_body=bytes.fromhex("8001020300cafeba"))),
        (0x58, GetMcMacAddressCommand(*ids)),
    )


def _standard_response_examples():
    ids = _ids()
    result = ResponseResult(0, 0)
    return (
        (0x80, ClearInitialStateResponse(*ids, result)),
        (0x81, SelectPackageResponse(*ids, result)),
        (0x82, DeselectPackageResponse(*ids, result)),
        (0x83, EnableChannelResponse(*ids, result)),
        (0x84, DisableChannelResponse(*ids, result)),
        (0x85, ResetChannelResponse(*ids, result)),
        (0x86, EnableChannelNetworkTxResponse(*ids, result)),
        (0x87, DisableChannelNetworkTxResponse(*ids, result)),
        (0x88, AenEnableResponse(*ids, result)),
        (0x89, SetLinkResponse(*ids, result)),
        (0x8A, GetLinkStatusResponse(*ids, LinkStatusFlags(0x80000001), 0x40000000, 0x12345678)),
        (0x8B, SetVlanFilterResponse(*ids, result)),
        (0x8C, EnableVlanResponse(*ids, result)),
        (0x8D, DisableVlanResponse(*ids, result)),
        (0x8E, SetMacAddressResponse(*ids, result)),
        (0x90, EnableBroadcastFilteringResponse(*ids, result)),
        (0x91, DisableBroadcastFilteringResponse(*ids, result)),
        (0x92, EnableGlobalMulticastFilteringResponse(*ids, result)),
        (0x93, DisableGlobalMulticastFilteringResponse(*ids, result)),
        (0x94, SetNcsiFlowControlResponse(*ids, result)),
        (0x95, _get_version_id_response(*ids, result)),
        (0x96, _get_capabilities_response(*ids, result)),
        (0x97, _get_parameters_response(*ids, result)),
        (0x98, _get_controller_packet_statistics_response(*ids, result)),
        (0x99, GetNcsiStatisticsResponse(*ids, result, rx_commands=1, dropped_commands=2, command_type_errors=3, command_checksum_errors=4, rx_packets=5, tx_packets=6, tx_aen_packets=7)),
        (0x9A, GetNcsiPassThroughStatisticsResponse(*ids, result, tx_packets=1, tx_dropped_packets=2, tx_channel_errors=3, tx_undersize_errors=4, rx_packets=5, rx_dropped_packets=6, rx_channel_errors=7, rx_undersize_errors=8, rx_oversize_errors=9)),
        (0x9B, GetPackageStatusResponse(*ids, hardware_arbitration_status=0x11223344)),
        (0xD0, OemControlResponse(*ids, result, IanaEnterpriseNumber(0x112233), b"\xca\xfe\xba\xbe")),
        (0xD1, PldmRequestOverNcsiOverRbtResponse(*ids, result, opaque_body=bytes.fromhex("8001020300cafeba"))),
        (0xD2, GetPackageUuidResponse(*ids, result, uuid=b"\x00\x11\x22\x33\x44\x55\x66\x77\x88\x99\xaa\xbb\xcc\xdd\xee\xff")),
        (0xD6, QueryPendingNcPldmRequestResponse(*ids, result, opaque_body=b"")),
        (0xD7, SendNcPldmReplyResponse(*ids, result, pending_request=1)),
        (0xD8, GetMcMacAddressResponse(*ids, mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f", b"\x1a\x1b\x1c\x1d\x1e\x1f"))),
    )


def _modeled_aen_examples():
    ids = _ids()
    return (
        (LinkStatusChangeAen(*ids, LinkStatusFlags(0x80000001), 0x11223344), "Link Status Change"),
        (ConfigurationRequiredAen(*ids), "Configuration Required"),
        (
            HostNetworkControllerDriverStatusChangeAen(*ids, HostDriverStatusFlags(0x80000001)),
            "Host Network Controller Driver Status Change",
        ),
    )


def _get_version_id_response(package_id, channel_id, instance_id, response_result):
    return GetVersionIdResponse(
        package_id,
        channel_id,
        instance_id,
        response_result,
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


def _get_capabilities_response(package_id, channel_id, instance_id, response_result):
    return GetCapabilitiesResponse(
        package_id,
        channel_id,
        instance_id,
        response_result,
        capabilities=0x00000083,
        broadcast_filter_capabilities=0x00000011,
        multicast_filter_capabilities=0x00000041,
        buffering_capabilities=0x00000100,
        aen_control_support=0x00000009,
        vlan_filter_count=4,
        mixed_filter_count=3,
        multicast_filter_count=2,
        unicast_filter_count=1,
        vlan_mode=5,
        channel_count=2,
    )


def _get_parameters_response(package_id, channel_id, instance_id, response_result):
    return GetParametersResponse(
        package_id,
        channel_id,
        instance_id,
        response_result,
        mac_address_enable_flags=0xA5,
        vlan_tag_enable_flags=0x0003,
        link_mode=0x00010001,
        broadcast_filter_mode=0x00010203,
        valid_modes=0x04000001,
        vlan_mode=5,
        flow_control_mode=6,
        aen_control_mode=0x00000009,
        mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
        vlan_tags=(0x1234,),
    )


def _get_controller_packet_statistics_response(package_id, channel_id, instance_id, response_result):
    fields = {field: index for index, field in enumerate(_CONTROLLER_STATISTICS_FIELD_NAMES, start=1)}
    return GetControllerPacketStatisticsResponse(
        package_id,
        channel_id,
        instance_id,
        response_result,
        **fields,
    )


def _ids():
    return PackageId(1), ChannelId(2), InstanceId(42)


_CONTROLLER_STATISTICS_FIELD_NAMES = (
    "counter_cleared",
    "rx_bytes",
    "tx_bytes",
    "rx_unicast_packets",
    "rx_multicast_packets",
    "rx_broadcast_packets",
    "tx_unicast_packets",
    "tx_multicast_packets",
    "tx_broadcast_packets",
    "fcs_errors",
    "alignment_errors",
    "false_carrier_detections",
    "rx_runt_packets",
    "rx_jabber_packets",
    "rx_pause_xon_frames",
    "rx_pause_xoff_frames",
    "tx_pause_xon_frames",
    "tx_pause_xoff_frames",
    "tx_single_collision_frames",
    "tx_multiple_collision_frames",
    "tx_late_collision_frames",
    "tx_excessive_collision_frames",
    "rx_control_frames",
    "rx_64_byte_frames",
    "rx_65_to_127_byte_frames",
    "rx_128_to_255_byte_frames",
    "rx_256_to_511_byte_frames",
    "rx_512_to_1023_byte_frames",
    "rx_1024_to_1522_byte_frames",
    "rx_1523_to_9022_byte_frames",
    "tx_64_byte_frames",
    "tx_65_to_127_byte_frames",
    "tx_128_to_255_byte_frames",
    "tx_256_to_511_byte_frames",
    "tx_512_to_1023_byte_frames",
    "tx_1024_to_1522_byte_frames",
    "tx_1523_to_9022_byte_frames",
    "rx_valid_bytes",
    "rx_error_runt_packets",
    "rx_error_jabber_packets",
)


if __name__ == "__main__":
    unittest.main()
