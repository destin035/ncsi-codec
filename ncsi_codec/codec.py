from struct import pack, unpack

from .errors import DecodeError, EncodeError, ValidationError
from .models import (
    AenEnableCommand,
    AenEnableResponse,
    AenModeFlags,
    ChannelId,
    ClearInitialStateCommand,
    ClearInitialStateResponse,
    ConfigurationRequiredAen,
    DecodedPayload,
    DeselectPackageCommand,
    DeselectPackageResponse,
    DisableChannelCommand,
    DisableChannelResponse,
    DisableBroadcastFilteringCommand,
    DisableBroadcastFilteringResponse,
    DisableChannelNetworkTxCommand,
    DisableChannelNetworkTxResponse,
    DisableGlobalMulticastFilteringCommand,
    DisableGlobalMulticastFilteringResponse,
    DisableVlanCommand,
    DisableVlanResponse,
    EnableBroadcastFilteringCommand,
    EnableBroadcastFilteringResponse,
    EnableChannelCommand,
    EnableChannelResponse,
    EnableChannelNetworkTxCommand,
    EnableChannelNetworkTxResponse,
    EnableGlobalMulticastFilteringCommand,
    EnableGlobalMulticastFilteringResponse,
    EnableVlanCommand,
    EnableVlanResponse,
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
    GetVersionIdCommand,
    GetVersionIdResponse,
    SetVlanFilterCommand,
    HostDriverStatusFlags,
    HostNetworkControllerDriverStatusChangeAen,
    GetCapabilitiesCommand,
    GetCapabilitiesResponse,
    GetParametersCommand,
    GetParametersResponse,
    InstanceId,
    IanaEnterpriseNumber,
    LinkStatusChangeAen,
    LinkStatusFlags,
    PackageId,
    PacketType,
    OemControlCommand,
    OemControlResponse,
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestCommand,
    QueryPendingNcPldmRequestResponse,
    RawPayload,
    ResponseResult,
    ResetChannelCommand,
    ResetChannelResponse,
    SendNcPldmReplyCommand,
    SendNcPldmReplyResponse,
    SelectPackageCommand,
    SelectPackageResponse,
    SetLinkCommand,
    SetLinkResponse,
    SetMacAddressCommand,
    SetMacAddressResponse,
    SetNcsiFlowControlCommand,
    SetNcsiFlowControlResponse,
    SetVlanFilterResponse,
    WireChecksum,
    AenType,
)

HEADER_LENGTH = 16
CHECKSUM_LENGTH = 4
REVISION = 0x01


def encode_payload(payload, *, checksum_override=None):
    if isinstance(payload, ClearInitialStateCommand):
        return _encode_empty_command(payload, PacketType.CLEAR_INITIAL_STATE_COMMAND, checksum_override)
    if isinstance(payload, SelectPackageCommand):
        return _encode_single_byte_command(
            payload,
            PacketType.SELECT_PACKAGE_COMMAND,
            payload.hardware_arbitration,
            "hardware_arbitration",
            checksum_override,
        )
    if isinstance(payload, DeselectPackageCommand):
        return _encode_empty_command(payload, PacketType.DESELECT_PACKAGE_COMMAND, checksum_override)
    if isinstance(payload, EnableChannelCommand):
        return _encode_empty_command(payload, PacketType.ENABLE_CHANNEL_COMMAND, checksum_override)
    if isinstance(payload, DisableChannelCommand):
        return _encode_single_byte_command(
            payload,
            PacketType.DISABLE_CHANNEL_COMMAND,
            payload.allow_link_down,
            "allow_link_down",
            checksum_override,
        )
    if isinstance(payload, ResetChannelCommand):
        return _encode_reserved_u32_command(payload, PacketType.RESET_CHANNEL_COMMAND, checksum_override)
    if isinstance(payload, EnableChannelNetworkTxCommand):
        return _encode_empty_command(payload, PacketType.ENABLE_CHANNEL_NETWORK_TX_COMMAND, checksum_override)
    if isinstance(payload, DisableChannelNetworkTxCommand):
        return _encode_empty_command(payload, PacketType.DISABLE_CHANNEL_NETWORK_TX_COMMAND, checksum_override)
    if isinstance(payload, AenEnableCommand):
        return _encode_aen_enable_command(payload, checksum_override)
    if isinstance(payload, SetLinkCommand):
        return _encode_set_link_command(payload, checksum_override)
    if isinstance(payload, GetLinkStatusCommand):
        return _encode_empty_command(payload, PacketType.GET_LINK_STATUS_COMMAND, checksum_override)
    if isinstance(payload, SetVlanFilterCommand):
        return _encode_set_vlan_filter_command(payload, checksum_override)
    if isinstance(payload, EnableVlanCommand):
        return _encode_single_byte_command(
            payload,
            PacketType.ENABLE_VLAN_COMMAND,
            payload.mode,
            "mode",
            checksum_override,
        )
    if isinstance(payload, DisableVlanCommand):
        return _encode_empty_command(payload, PacketType.DISABLE_VLAN_COMMAND, checksum_override)
    if isinstance(payload, SetMacAddressCommand):
        return _encode_set_mac_address_command(payload, checksum_override)
    if isinstance(payload, EnableBroadcastFilteringCommand):
        return _encode_u32_command(
            payload,
            PacketType.ENABLE_BROADCAST_FILTERING_COMMAND,
            payload.mode,
            checksum_override,
        )
    if isinstance(payload, DisableBroadcastFilteringCommand):
        return _encode_empty_command(payload, PacketType.DISABLE_BROADCAST_FILTERING_COMMAND, checksum_override)
    if isinstance(payload, EnableGlobalMulticastFilteringCommand):
        return _encode_u32_command(
            payload,
            PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND,
            payload.mode,
            checksum_override,
        )
    if isinstance(payload, DisableGlobalMulticastFilteringCommand):
        return _encode_empty_command(payload, PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND, checksum_override)
    if isinstance(payload, SetNcsiFlowControlCommand):
        return _encode_single_byte_command(
            payload,
            PacketType.SET_NCSI_FLOW_CONTROL_COMMAND,
            payload.mode,
            "mode",
            checksum_override,
        )
    if isinstance(payload, GetControllerPacketStatisticsCommand):
        return _encode_empty_command(
            payload,
            PacketType.GET_CONTROLLER_PACKET_STATISTICS_COMMAND,
            checksum_override,
        )
    if isinstance(payload, GetNcsiStatisticsCommand):
        return _encode_empty_command(payload, PacketType.GET_NCSI_STATISTICS_COMMAND, checksum_override)
    if isinstance(payload, GetNcsiPassThroughStatisticsCommand):
        return _encode_empty_command(
            payload,
            PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND,
            checksum_override,
        )
    if isinstance(payload, GetPackageStatusCommand):
        return _encode_empty_command(payload, PacketType.GET_PACKAGE_STATUS_COMMAND, checksum_override)
    if isinstance(payload, GetVersionIdCommand):
        return _encode_get_version_id_command(payload, checksum_override)
    if isinstance(payload, GetCapabilitiesCommand):
        return _encode_empty_command(payload, PacketType.GET_CAPABILITIES_COMMAND, checksum_override)
    if isinstance(payload, GetParametersCommand):
        return _encode_empty_command(payload, PacketType.GET_PARAMETERS_COMMAND, checksum_override)
    if isinstance(payload, OemControlCommand):
        return _encode_oem_control_command(payload, checksum_override)
    if isinstance(payload, PldmRequestOverNcsiOverRbtCommand):
        return _encode_opaque_standard_body_command(
            payload,
            PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND,
            "PLDM Request over NC-SI over RBT",
            checksum_override,
        )
    if isinstance(payload, GetPackageUuidCommand):
        return _encode_empty_command(payload, PacketType.GET_PACKAGE_UUID_COMMAND, checksum_override)
    if isinstance(payload, GetMcMacAddressCommand):
        return _encode_empty_command(payload, PacketType.GET_MC_MAC_ADDRESS_COMMAND, checksum_override)
    if isinstance(payload, QueryPendingNcPldmRequestCommand):
        return _encode_empty_command(
            payload,
            PacketType.QUERY_PENDING_NC_PLDM_REQUEST_COMMAND,
            checksum_override,
        )
    if isinstance(payload, SendNcPldmReplyCommand):
        return _encode_opaque_standard_body_command(
            payload,
            PacketType.SEND_NC_PLDM_REPLY_COMMAND,
            "Send NC PLDM Reply",
            checksum_override,
        )
    if isinstance(payload, ClearInitialStateResponse):
        return _encode_simple_response(payload, PacketType.CLEAR_INITIAL_STATE_RESPONSE, checksum_override)
    if isinstance(payload, SelectPackageResponse):
        return _encode_simple_response(payload, PacketType.SELECT_PACKAGE_RESPONSE, checksum_override)
    if isinstance(payload, DeselectPackageResponse):
        return _encode_simple_response(payload, PacketType.DESELECT_PACKAGE_RESPONSE, checksum_override)
    if isinstance(payload, EnableChannelResponse):
        return _encode_simple_response(payload, PacketType.ENABLE_CHANNEL_RESPONSE, checksum_override)
    if isinstance(payload, DisableChannelResponse):
        return _encode_simple_response(payload, PacketType.DISABLE_CHANNEL_RESPONSE, checksum_override)
    if isinstance(payload, ResetChannelResponse):
        return _encode_simple_response(payload, PacketType.RESET_CHANNEL_RESPONSE, checksum_override)
    if isinstance(payload, EnableChannelNetworkTxResponse):
        return _encode_simple_response(payload, PacketType.ENABLE_CHANNEL_NETWORK_TX_RESPONSE, checksum_override)
    if isinstance(payload, DisableChannelNetworkTxResponse):
        return _encode_simple_response(payload, PacketType.DISABLE_CHANNEL_NETWORK_TX_RESPONSE, checksum_override)
    if isinstance(payload, AenEnableResponse):
        return _encode_simple_response(payload, PacketType.AEN_ENABLE_RESPONSE, checksum_override)
    if isinstance(payload, SetLinkResponse):
        return _encode_simple_response(payload, PacketType.SET_LINK_RESPONSE, checksum_override)
    if isinstance(payload, GetLinkStatusResponse):
        return _encode_get_link_status_response(payload, checksum_override)
    if isinstance(payload, SetVlanFilterResponse):
        return _encode_simple_response(payload, PacketType.SET_VLAN_FILTER_RESPONSE, checksum_override)
    if isinstance(payload, EnableVlanResponse):
        return _encode_simple_response(payload, PacketType.ENABLE_VLAN_RESPONSE, checksum_override)
    if isinstance(payload, DisableVlanResponse):
        return _encode_simple_response(payload, PacketType.DISABLE_VLAN_RESPONSE, checksum_override)
    if isinstance(payload, SetMacAddressResponse):
        return _encode_simple_response(payload, PacketType.SET_MAC_ADDRESS_RESPONSE, checksum_override)
    if isinstance(payload, EnableBroadcastFilteringResponse):
        return _encode_simple_response(payload, PacketType.ENABLE_BROADCAST_FILTERING_RESPONSE, checksum_override)
    if isinstance(payload, DisableBroadcastFilteringResponse):
        return _encode_simple_response(payload, PacketType.DISABLE_BROADCAST_FILTERING_RESPONSE, checksum_override)
    if isinstance(payload, EnableGlobalMulticastFilteringResponse):
        return _encode_simple_response(payload, PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE, checksum_override)
    if isinstance(payload, DisableGlobalMulticastFilteringResponse):
        return _encode_simple_response(payload, PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE, checksum_override)
    if isinstance(payload, SetNcsiFlowControlResponse):
        return _encode_simple_response(payload, PacketType.SET_NCSI_FLOW_CONTROL_RESPONSE, checksum_override)
    if isinstance(payload, GetControllerPacketStatisticsResponse):
        return _encode_get_controller_packet_statistics_response(payload, checksum_override)
    if isinstance(payload, GetNcsiStatisticsResponse):
        return _encode_get_ncsi_statistics_response(payload, checksum_override)
    if isinstance(payload, GetNcsiPassThroughStatisticsResponse):
        return _encode_get_ncsi_pass_through_statistics_response(payload, checksum_override)
    if isinstance(payload, GetPackageStatusResponse):
        return _encode_get_package_status_response(payload, checksum_override)
    if isinstance(payload, GetVersionIdResponse):
        return _encode_get_version_id_response(payload, checksum_override)
    if isinstance(payload, GetCapabilitiesResponse):
        return _encode_get_capabilities_response(payload, checksum_override)
    if isinstance(payload, GetParametersResponse):
        return _encode_get_parameters_response(payload, checksum_override)
    if isinstance(payload, OemControlResponse):
        return _encode_oem_control_response(payload, checksum_override)
    if isinstance(payload, PldmRequestOverNcsiOverRbtResponse):
        return _encode_opaque_standard_body_response(
            payload,
            PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE,
            "PLDM Request over NC-SI over RBT",
            checksum_override,
        )
    if isinstance(payload, GetPackageUuidResponse):
        return _encode_get_package_uuid_response(payload, checksum_override)
    if isinstance(payload, GetMcMacAddressResponse):
        return _encode_get_mc_mac_address_response(payload, checksum_override)
    if isinstance(payload, QueryPendingNcPldmRequestResponse):
        return _encode_opaque_standard_body_response(
            payload,
            PacketType.QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE,
            "Query Pending NC PLDM Request",
            checksum_override,
            allow_empty=True,
        )
    if isinstance(payload, SendNcPldmReplyResponse):
        return _encode_send_nc_pldm_reply_response(payload, checksum_override)
    if isinstance(payload, LinkStatusChangeAen):
        return _encode_link_status_change_aen(payload, checksum_override)
    if isinstance(payload, ConfigurationRequiredAen):
        return _encode_aen(payload, AenType.CONFIGURATION_REQUIRED, b"", checksum_override)
    if isinstance(payload, HostNetworkControllerDriverStatusChangeAen):
        return _encode_aen(
            payload,
            AenType.HOST_NETWORK_CONTROLLER_DRIVER_STATUS_CHANGE,
            pack("!I", payload.host_driver_status.raw),
            checksum_override,
        )
    if isinstance(payload, RawPayload):
        return _encode_raw_payload(payload, checksum_override)
    raise EncodeError("unsupported payload model")


def decode_payload(data, *, strict=True):
    if len(data) < HEADER_LENGTH + CHECKSUM_LENGTH:
        raise DecodeError("NC-SI Payload is too short")

    header = data[:HEADER_LENGTH]
    mc_id, revision, reserved, instance, packet_type, channel_byte, payload_length = unpack(
        "!BBBBBBH", header[:8]
    )
    reserved_tail = header[8:16]
    checksum_offset = HEADER_LENGTH + _align4(payload_length)
    expected_length = checksum_offset + CHECKSUM_LENGTH
    if len(data) < expected_length:
        raise ValidationError("NC-SI Payload length does not match the header")
    if strict and len(data) != expected_length:
        raise ValidationError("NC-SI Payload length does not match the header")
    trailing_bytes = data[expected_length:]
    diagnostics = []
    if revision != REVISION:
        if strict:
            raise ValidationError("unsupported NC-SI packet revision")
        diagnostics.append("unsupported revision")
    if mc_id != 0 or reserved != 0 or reserved_tail != b"\x00" * 8:
        if strict:
            raise ValidationError("reserved NC-SI header fields must be zero")
        diagnostics.append("reserved header fields")

    payload_bytes = data[HEADER_LENGTH : HEADER_LENGTH + payload_length]
    wire_checksum_value = int.from_bytes(
        data[checksum_offset : checksum_offset + CHECKSUM_LENGTH], "big"
    )
    calculated_checksum = _calculate_checksum(data[: HEADER_LENGTH + payload_length])
    if trailing_bytes:
        diagnostics.append("trailing bytes")
    wire_checksum = WireChecksum(
        value=wire_checksum_value,
        calculated=calculated_checksum,
        valid=wire_checksum_value == calculated_checksum,
    )
    if strict and not wire_checksum.valid:
        raise ValidationError("NC-SI Payload checksum is invalid")
    if not wire_checksum.valid:
        diagnostics.append("invalid checksum")

    package_id = PackageId((channel_byte >> 5) & 0x7)
    channel_id = ChannelId(channel_byte & 0x1F)
    instance_id = InstanceId(instance)

    if packet_type == PacketType.CLEAR_INITIAL_STATE_COMMAND:
        if payload_length != 0:
            raise ValidationError("Clear Initial State Control Command payload must be empty")
        payload = ClearInitialStateCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.SELECT_PACKAGE_COMMAND:
        payload = _decode_single_byte_command(
            SelectPackageCommand,
            "Select Package",
            "hardware_arbitration",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.DESELECT_PACKAGE_COMMAND:
        if payload_length != 0:
            raise ValidationError("Deselect Package Control Command payload must be empty")
        payload = DeselectPackageCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.ENABLE_CHANNEL_COMMAND:
        if payload_length != 0:
            raise ValidationError("Enable Channel Control Command payload must be empty")
        payload = EnableChannelCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.DISABLE_CHANNEL_COMMAND:
        payload = _decode_single_byte_command(
            DisableChannelCommand,
            "Disable Channel",
            "allow_link_down",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.RESET_CHANNEL_COMMAND:
        if payload_bytes != b"\x00\x00\x00\x00":
            raise ValidationError("Reset Channel Control Command payload must be 4 reserved zero bytes")
        payload = ResetChannelCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.ENABLE_CHANNEL_NETWORK_TX_COMMAND:
        if payload_length != 0:
            raise ValidationError("Enable Channel Network TX Control Command payload must be empty")
        payload = EnableChannelNetworkTxCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.DISABLE_CHANNEL_NETWORK_TX_COMMAND:
        if payload_length != 0:
            raise ValidationError("Disable Channel Network TX Control Command payload must be empty")
        payload = DisableChannelNetworkTxCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.AEN_ENABLE_COMMAND:
        if len(payload_bytes) != 8:
            raise ValidationError("AEN Enable Control Command payload must be 8 bytes")
        if payload_bytes[:3] != b"\x00\x00\x00":
            raise ValidationError("AEN Enable Control Command reserved fields must be zero")
        mode = unpack("!I", payload_bytes[4:8])[0]
        payload = AenEnableCommand(
            package_id,
            channel_id,
            instance_id,
            mc_id=payload_bytes[3],
            mode=AenModeFlags(mode),
        )
    elif packet_type == PacketType.SET_LINK_COMMAND:
        if len(payload_bytes) != 8:
            raise ValidationError("Set Link Control Command payload must be 8 bytes")
        link_mode, oem_link_mode = unpack("!II", payload_bytes)
        payload = SetLinkCommand(package_id, channel_id, instance_id, link_mode, oem_link_mode)
    elif packet_type == PacketType.GET_LINK_STATUS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Link Status Control Command payload must be empty")
        payload = GetLinkStatusCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.SET_VLAN_FILTER_COMMAND:
        payload = _decode_set_vlan_filter_command(
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.ENABLE_VLAN_COMMAND:
        payload = _decode_single_byte_command(
            EnableVlanCommand,
            "Enable VLAN",
            "mode",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_VLAN_COMMAND:
        if payload_length != 0:
            if strict:
                raise ValidationError("Disable VLAN Control Command payload must be empty")
            diagnostics.append("invalid known body length")
        payload = DisableVlanCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.SET_MAC_ADDRESS_COMMAND:
        payload = _decode_set_mac_address_command(
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.ENABLE_BROADCAST_FILTERING_COMMAND:
        payload = _decode_u32_command(
            EnableBroadcastFilteringCommand,
            "Enable Broadcast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_BROADCAST_FILTERING_COMMAND:
        if payload_length != 0:
            if strict:
                raise ValidationError("Disable Broadcast Filtering Control Command payload must be empty")
            diagnostics.append("invalid known body length")
        payload = DisableBroadcastFilteringCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND:
        payload = _decode_u32_command(
            EnableGlobalMulticastFilteringCommand,
            "Enable Global Multicast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND:
        if payload_length != 0:
            if strict:
                raise ValidationError("Disable Global Multicast Filtering Control Command payload must be empty")
            diagnostics.append("invalid known body length")
        payload = DisableGlobalMulticastFilteringCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.SET_NCSI_FLOW_CONTROL_COMMAND:
        payload = _decode_single_byte_command(
            SetNcsiFlowControlCommand,
            "Set NC-SI Flow Control",
            "mode",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.GET_CONTROLLER_PACKET_STATISTICS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Controller Packet Statistics Control Command payload must be empty")
        payload = GetControllerPacketStatisticsCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_NCSI_STATISTICS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get NC-SI Statistics Control Command payload must be empty")
        payload = GetNcsiStatisticsCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get NC-SI Pass-through Statistics Control Command payload must be empty")
        payload = GetNcsiPassThroughStatisticsCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_PACKAGE_STATUS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Package Status Control Command payload must be empty")
        payload = GetPackageStatusCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_VERSION_ID_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Version ID Control Command payload must be empty")
        payload = GetVersionIdCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_CAPABILITIES_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Capabilities Control Command payload must be empty")
        payload = GetCapabilitiesCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_PARAMETERS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Parameters Control Command payload must be empty")
        payload = GetParametersCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.OEM_COMMAND:
        payload = _decode_oem_control_command(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND:
        payload = _decode_opaque_standard_body_command(
            PldmRequestOverNcsiOverRbtCommand,
            "PLDM Request over NC-SI over RBT",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.GET_PACKAGE_UUID_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get Package UUID Control Command payload must be empty")
        payload = GetPackageUuidCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.GET_MC_MAC_ADDRESS_COMMAND:
        if payload_length != 0:
            raise ValidationError("Get MC MAC Address Control Command payload must be empty")
        payload = GetMcMacAddressCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.QUERY_PENDING_NC_PLDM_REQUEST_COMMAND:
        if payload_length != 0:
            raise ValidationError("Query Pending NC PLDM Request Control Command payload must be empty")
        payload = QueryPendingNcPldmRequestCommand(package_id, channel_id, instance_id)
    elif packet_type == PacketType.SEND_NC_PLDM_REPLY_COMMAND:
        payload = _decode_opaque_standard_body_command(
            SendNcPldmReplyCommand,
            "Send NC PLDM Reply",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.CLEAR_INITIAL_STATE_RESPONSE:
        payload = _decode_simple_response(
            ClearInitialStateResponse,
            "Clear Initial State",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.SELECT_PACKAGE_RESPONSE:
        payload = _decode_simple_response(
            SelectPackageResponse,
            "Select Package",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.DESELECT_PACKAGE_RESPONSE:
        payload = _decode_simple_response(
            DeselectPackageResponse,
            "Deselect Package",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.ENABLE_CHANNEL_RESPONSE:
        payload = _decode_simple_response(
            EnableChannelResponse,
            "Enable Channel",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.DISABLE_CHANNEL_RESPONSE:
        payload = _decode_simple_response(
            DisableChannelResponse,
            "Disable Channel",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.RESET_CHANNEL_RESPONSE:
        payload = _decode_simple_response(
            ResetChannelResponse,
            "Reset Channel",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.ENABLE_CHANNEL_NETWORK_TX_RESPONSE:
        payload = _decode_simple_response(
            EnableChannelNetworkTxResponse,
            "Enable Channel Network TX",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.DISABLE_CHANNEL_NETWORK_TX_RESPONSE:
        payload = _decode_simple_response(
            DisableChannelNetworkTxResponse,
            "Disable Channel Network TX",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.AEN_ENABLE_RESPONSE:
        payload = _decode_simple_response(
            AenEnableResponse,
            "AEN Enable",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.SET_LINK_RESPONSE:
        payload = _decode_simple_response(
            SetLinkResponse,
            "Set Link",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.GET_LINK_STATUS_RESPONSE:
        payload = _decode_get_link_status_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.SET_VLAN_FILTER_RESPONSE:
        payload = _decode_simple_response(
            SetVlanFilterResponse,
            "Set VLAN Filter",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.ENABLE_VLAN_RESPONSE:
        payload = _decode_simple_response(
            EnableVlanResponse,
            "Enable VLAN",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_VLAN_RESPONSE:
        payload = _decode_simple_response(
            DisableVlanResponse,
            "Disable VLAN",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.SET_MAC_ADDRESS_RESPONSE:
        payload = _decode_simple_response(
            SetMacAddressResponse,
            "Set MAC Address",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.ENABLE_BROADCAST_FILTERING_RESPONSE:
        payload = _decode_simple_response(
            EnableBroadcastFilteringResponse,
            "Enable Broadcast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_BROADCAST_FILTERING_RESPONSE:
        payload = _decode_simple_response(
            DisableBroadcastFilteringResponse,
            "Disable Broadcast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE:
        payload = _decode_simple_response(
            EnableGlobalMulticastFilteringResponse,
            "Enable Global Multicast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE:
        payload = _decode_simple_response(
            DisableGlobalMulticastFilteringResponse,
            "Disable Global Multicast Filtering",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.SET_NCSI_FLOW_CONTROL_RESPONSE:
        payload = _decode_simple_response(
            SetNcsiFlowControlResponse,
            "Set NC-SI Flow Control",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    elif packet_type == PacketType.GET_CONTROLLER_PACKET_STATISTICS_RESPONSE:
        payload = _decode_get_controller_packet_statistics_response(
            package_id, channel_id, instance_id, payload_bytes
        )
    elif packet_type == PacketType.GET_NCSI_STATISTICS_RESPONSE:
        payload = _decode_get_ncsi_statistics_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE:
        payload = _decode_get_ncsi_pass_through_statistics_response(
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
        )
    elif packet_type == PacketType.GET_PACKAGE_STATUS_RESPONSE:
        payload = _decode_get_package_status_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.GET_VERSION_ID_RESPONSE:
        try:
            payload = _decode_get_version_id_response(
                package_id, channel_id, instance_id, payload_bytes
            )
        except ValidationError:
            if strict:
                raise
            diagnostics.append("invalid known body length")
            payload = RawPayload(
                package_id=package_id,
                channel_id=channel_id,
                instance_id=instance_id,
                packet_type=packet_type,
                name="Get Version ID",
                raw_body=payload_bytes,
            )
    elif packet_type == PacketType.GET_CAPABILITIES_RESPONSE:
        payload = _decode_get_capabilities_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.GET_PARAMETERS_RESPONSE:
        payload = _decode_get_parameters_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.OEM_RESPONSE:
        payload = _decode_oem_control_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE:
        payload = _decode_opaque_standard_body_response(
            PldmRequestOverNcsiOverRbtResponse,
            "PLDM Request over NC-SI over RBT",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            allow_empty=False,
        )
    elif packet_type == PacketType.GET_PACKAGE_UUID_RESPONSE:
        payload = _decode_get_package_uuid_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.GET_MC_MAC_ADDRESS_RESPONSE:
        payload = _decode_get_mc_mac_address_response(package_id, channel_id, instance_id, payload_bytes)
    elif packet_type == PacketType.QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE:
        payload = _decode_opaque_standard_body_response(
            QueryPendingNcPldmRequestResponse,
            "Query Pending NC PLDM Request",
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            allow_empty=True,
        )
    elif packet_type == PacketType.SEND_NC_PLDM_REPLY_RESPONSE:
        payload = _decode_send_nc_pldm_reply_response(
            package_id,
            channel_id,
            instance_id,
            payload_bytes,
            strict=strict,
            diagnostics=diagnostics,
        )
    else:
        if packet_type < 0x80:
            payload = RawPayload(
                package_id=package_id,
                channel_id=channel_id,
                instance_id=instance_id,
                packet_type=packet_type,
                name="Unknown Control Command",
                raw_body=payload_bytes,
            )
        elif packet_type == 0xFF:
            if payload_length < 4:
                raise ValidationError("AEN payload must include an AEN header")
            if payload_bytes[:3] != b"\x00\x00\x00":
                if strict:
                    raise ValidationError("AEN reserved fields must be zero")
                diagnostics.append("reserved AEN fields")
            aen_type = payload_bytes[3]
            aen_body = payload_bytes[4:]
            if aen_type == AenType.LINK_STATUS_CHANGE:
                payload = _decode_link_status_change_aen(package_id, channel_id, instance_id, aen_body)
            elif aen_type == AenType.CONFIGURATION_REQUIRED:
                payload = _decode_configuration_required_aen(package_id, channel_id, instance_id, aen_body)
            elif aen_type == AenType.HOST_NETWORK_CONTROLLER_DRIVER_STATUS_CHANGE:
                payload = _decode_host_driver_status_change_aen(
                    package_id,
                    channel_id,
                    instance_id,
                    aen_body,
                )
            else:
                payload = RawPayload(
                    package_id=package_id,
                    channel_id=channel_id,
                    instance_id=instance_id,
                    packet_type=packet_type,
                    name="Unknown AEN",
                    raw_body=aen_body,
                    aen_type=aen_type,
                )
        else:
            if payload_length < 4:
                raise ValidationError("Unknown Control Response payload must include Response Result")
            response_code, reason_code = unpack("!HH", payload_bytes[:4])
            payload = RawPayload(
                package_id=package_id,
                channel_id=channel_id,
                instance_id=instance_id,
                packet_type=packet_type,
                name="Unknown Control Response",
                raw_body=payload_bytes[4:],
                response_result=ResponseResult(response_code, reason_code),
            )

    return DecodedPayload(
        payload=payload,
        raw=data,
        wire_checksum=wire_checksum,
        diagnostics=tuple(diagnostics),
        trailing_bytes=trailing_bytes,
    )


def _encode_get_version_id_command(command, checksum_override):
    return _encode_empty_command(command, PacketType.GET_VERSION_ID_COMMAND, checksum_override)


def _encode_empty_command(command, packet_type, checksum_override):
    header = _build_header(command.instance_id, packet_type, command.package_id, command.channel_id, 0)
    return _append_checksum(header, b"", checksum_override)


def _encode_single_byte_command(command, packet_type, value, name, checksum_override):
    body = b"\x00\x00\x00" + bytes([_validate_byte(name, value)])
    header = _build_header(command.instance_id, packet_type, command.package_id, command.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _encode_reserved_u32_command(command, packet_type, checksum_override):
    body = b"\x00\x00\x00\x00"
    header = _build_header(command.instance_id, packet_type, command.package_id, command.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _encode_u32_command(command, packet_type, value, checksum_override):
    body = pack("!I", value)
    header = _build_header(command.instance_id, packet_type, command.package_id, command.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _encode_set_link_command(command, checksum_override):
    body = pack("!II", command.link_mode, command.oem_link_mode)
    header = _build_header(
        command.instance_id,
        PacketType.SET_LINK_COMMAND,
        command.package_id,
        command.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_aen_enable_command(command, checksum_override):
    body = b"\x00\x00\x00" + bytes([_validate_byte("mc_id", command.mc_id)]) + pack("!I", command.mode.raw)
    header = _build_header(
        command.instance_id,
        PacketType.AEN_ENABLE_COMMAND,
        command.package_id,
        command.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_set_vlan_filter_command(command, checksum_override):
    body = pack(
        "!HHHBB",
        0,
        command.vlan_id,
        0,
        _validate_byte("filter_index", command.filter_index),
        _validate_byte("enable", command.enable),
    )
    header = _build_header(
        command.instance_id,
        PacketType.SET_VLAN_FILTER_COMMAND,
        command.package_id,
        command.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_set_mac_address_command(command, checksum_override):
    if len(command.mac_address) != 6:
        raise EncodeError("mac_address must be exactly 6 bytes")
    body = command.mac_address + bytes([
        _validate_byte("mac_address_index", command.mac_address_index),
        _validate_byte("address_type_and_operation", command.address_type_and_operation),
    ])
    header = _build_header(
        command.instance_id,
        PacketType.SET_MAC_ADDRESS_COMMAND,
        command.package_id,
        command.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_version_id_response(response, checksum_override):
    firmware_name = response.firmware_name
    if len(firmware_name) > 12:
        raise EncodeError("firmware_name must be at most 12 bytes")
    body = pack(
        "!HHBBBB3xB12sIHHHHI",
        response.response_result.code,
        response.response_result.reason,
        response.major,
        response.minor,
        response.update,
        response.alpha1,
        response.alpha2,
        firmware_name.ljust(12, b"\x00"),
        response.firmware_version,
        response.pci_vendor_id,
        response.pci_device_id,
        response.pci_subsystem_vendor_id,
        response.pci_subsystem_id,
        response.manufacturer_id,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_VERSION_ID_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_simple_response(response, packet_type, checksum_override):
    body = pack("!HH", response.response_result.code, response.response_result.reason)
    header = _build_header(
        response.instance_id,
        packet_type,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_capabilities_response(response, checksum_override):
    body = pack(
        "!HHIIIIIBBBB2xBB",
        response.response_result.code,
        response.response_result.reason,
        response.capabilities,
        response.broadcast_filter_capabilities,
        response.multicast_filter_capabilities,
        response.buffering_capabilities,
        response.aen_control_support,
        response.vlan_filter_count,
        response.mixed_filter_count,
        response.multicast_filter_count,
        response.unicast_filter_count,
        response.vlan_mode,
        response.channel_count,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_CAPABILITIES_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_link_status_response(response, checksum_override):
    body = pack(
        "!HHIII",
        response.response_result.code,
        response.response_result.reason,
        response.link_status.raw,
        response.other_indications,
        response.oem_link_status,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_LINK_STATUS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_controller_packet_statistics_response(response, checksum_override):
    values = [getattr(response, field) for field in _CONTROLLER_PACKET_STATISTICS_FIELDS]
    body = pack(
        "!HH" + "Q" * 9 + "I" * 28 + "Q" + "I" * 2,
        response.response_result.code,
        response.response_result.reason,
        *values,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_CONTROLLER_PACKET_STATISTICS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_ncsi_statistics_response(response, checksum_override):
    values = [getattr(response, field) for field in _NCSI_STATISTICS_FIELDS]
    body = pack(
        "!HH" + "I" * 7,
        response.response_result.code,
        response.response_result.reason,
        *values,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_NCSI_STATISTICS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_ncsi_pass_through_statistics_response(response, checksum_override):
    values = [getattr(response, field) for field in _NCSI_PASS_THROUGH_STATISTICS_FIELDS]
    body = pack(
        "!HH" + "I" * 9,
        response.response_result.code,
        response.response_result.reason,
        *values,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_package_status_response(response, checksum_override):
    body = pack(
        "!HHI",
        response.response_result.code,
        response.response_result.reason,
        response.hardware_arbitration_status,
    )
    header = _build_header(
        response.instance_id,
        PacketType.GET_PACKAGE_STATUS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_parameters_response(response, checksum_override):
    if response.mac_address_count != len(response.mac_addresses):
        raise EncodeError("mac_address_count must match mac_addresses length")
    if response.vlan_tag_count != len(response.vlan_tags):
        raise EncodeError("vlan_tag_count must match vlan_tags length")
    for mac_address in response.mac_addresses:
        if len(mac_address) != 6:
            raise EncodeError("MAC address entries must be exactly 6 bytes")
    body = pack(
        "!HHB2xBBxHIIIBB2xI",
        response.response_result.code,
        response.response_result.reason,
        response.mac_address_count,
        response.mac_address_enable_flags,
        response.vlan_tag_count,
        response.vlan_tag_enable_flags,
        response.link_mode,
        response.broadcast_filter_mode,
        response.valid_modes,
        response.vlan_mode,
        response.flow_control_mode,
        response.aen_control_mode,
    )
    body += b"".join(response.mac_addresses)
    body += pack("!" + "H" * len(response.vlan_tags), *response.vlan_tags)
    header = _build_header(
        response.instance_id,
        PacketType.GET_PARAMETERS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_raw_payload(payload, checksum_override):
    packet_type = _validate_byte("packet_type", payload.packet_type)
    body = payload.raw_body
    if packet_type == 0xFF:
        if payload.aen_type is None:
            raise EncodeError("raw AEN payload requires aen_type")
        body = b"\x00\x00\x00" + bytes([_validate_byte("aen_type", payload.aen_type)]) + body
    elif packet_type >= 0x80:
        if payload.response_result is None:
            raise EncodeError("raw Control Response requires response_result")
        body = pack("!HH", payload.response_result.code, payload.response_result.reason) + body
    header = _build_header(
        payload.instance_id,
        packet_type,
        payload.package_id,
        payload.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_oem_control_command(command, checksum_override):
    body = _encode_iana_enterprise_number(command.iana_enterprise_number) + command.raw_body
    header = _build_header(command.instance_id, PacketType.OEM_COMMAND, command.package_id, command.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _encode_oem_control_response(response, checksum_override):
    body = pack("!HH", response.response_result.code, response.response_result.reason)
    body += _encode_iana_enterprise_number(response.iana_enterprise_number) + response.raw_body
    header = _build_header(response.instance_id, PacketType.OEM_RESPONSE, response.package_id, response.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _encode_opaque_standard_body_command(command, packet_type, name, checksum_override):
    _validate_opaque_standard_body(name, command.opaque_body, allow_empty=False)
    header = _build_header(
        command.instance_id,
        packet_type,
        command.package_id,
        command.channel_id,
        len(command.opaque_body),
    )
    return _append_checksum(header, command.opaque_body, checksum_override)


def _encode_opaque_standard_body_response(
    response,
    packet_type,
    name,
    checksum_override,
    *,
    allow_empty=False,
):
    _validate_opaque_standard_body(name, response.opaque_body, allow_empty=allow_empty)
    body = pack("!HH", response.response_result.code, response.response_result.reason)
    body += response.opaque_body
    header = _build_header(
        response.instance_id,
        packet_type,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_send_nc_pldm_reply_response(response, checksum_override):
    pending_request = _validate_byte("pending_request", response.pending_request)
    if pending_request not in (0, 1):
        raise EncodeError("pending_request must be 0 or 1")
    body = pack(
        "!HH3xB",
        response.response_result.code,
        response.response_result.reason,
        pending_request,
    )
    header = _build_header(
        response.instance_id,
        PacketType.SEND_NC_PLDM_REPLY_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_package_uuid_response(response, checksum_override):
    if len(response.uuid) != 16:
        raise EncodeError("uuid must be exactly 16 bytes")
    body = pack("!HH", response.response_result.code, response.response_result.reason) + response.uuid
    header = _build_header(
        response.instance_id,
        PacketType.GET_PACKAGE_UUID_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _encode_get_mc_mac_address_response(response, checksum_override):
    if response.address_count != len(response.mac_addresses):
        raise EncodeError("address_count must match mac_addresses length")
    for mac_address in response.mac_addresses:
        if len(mac_address) != 6:
            raise EncodeError("MAC address entries must be exactly 6 bytes")
    body = pack(
        "!HHB3x",
        response.response_result.code,
        response.response_result.reason,
        response.address_count,
    ) + b"".join(response.mac_addresses)
    header = _build_header(
        response.instance_id,
        PacketType.GET_MC_MAC_ADDRESS_RESPONSE,
        response.package_id,
        response.channel_id,
        len(body),
    )
    return _append_checksum(header, body, checksum_override)


def _decode_oem_control_command(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) < 4:
        raise ValidationError("OEM Control Command payload must include OEM Envelope")
    return OemControlCommand(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        iana_enterprise_number=_decode_iana_enterprise_number(payload_bytes[:4]),
        raw_body=payload_bytes[4:],
    )


def _decode_oem_control_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) < 8:
        raise ValidationError("OEM Control Response payload must include Response Result and OEM Envelope")
    response_code, reason_code = unpack("!HH", payload_bytes[:4])
    return OemControlResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        iana_enterprise_number=_decode_iana_enterprise_number(payload_bytes[4:8]),
        raw_body=payload_bytes[8:],
    )


def _decode_opaque_standard_body_command(model, name, package_id, channel_id, instance_id, payload_bytes):
    _validate_opaque_standard_body(name, payload_bytes, allow_empty=False)
    return model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        opaque_body=payload_bytes,
    )


def _decode_opaque_standard_body_response(
    model,
    name,
    package_id,
    channel_id,
    instance_id,
    payload_bytes,
    *,
    allow_empty,
):
    if len(payload_bytes) < 4:
        raise ValidationError("%s Control Response payload must include Response Result" % name)
    response_code, reason_code = unpack("!HH", payload_bytes[:4])
    opaque_body = payload_bytes[4:]
    _validate_opaque_standard_body(name, opaque_body, allow_empty=allow_empty)
    return model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        opaque_body=opaque_body,
    )


def _validate_opaque_standard_body(name, body, *, allow_empty):
    if not body and allow_empty:
        return
    if len(body) < 4:
        raise ValidationError("%s opaque standard body must include PLDM Message Common Fields" % name)


def _decode_send_nc_pldm_reply_response(
    package_id,
    channel_id,
    instance_id,
    payload_bytes,
    *,
    strict=True,
    diagnostics=None,
):
    if len(payload_bytes) < 8:
        raise ValidationError("Send NC PLDM Reply Control Response payload must be 8 bytes")
    if len(payload_bytes) != 8:
        if strict:
            raise ValidationError("Send NC PLDM Reply Control Response payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", payload_bytes[:4])
    if payload_bytes[4:7] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("Send NC PLDM Reply Control Response reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved response fields")
    pending_request = payload_bytes[7] & 0x01
    if payload_bytes[7] & 0xFE:
        if strict:
            raise ValidationError("Send NC PLDM Reply Control Response reserved flag bits must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved response fields")
    return SendNcPldmReplyResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        pending_request=pending_request,
    )


def _decode_get_package_uuid_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 20:
        raise ValidationError("Get Package UUID Control Response payload must be 20 bytes")
    response_code, reason_code = unpack("!HH", payload_bytes[:4])
    return GetPackageUuidResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        uuid=payload_bytes[4:20],
    )


def _decode_get_mc_mac_address_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) < 8:
        raise ValidationError("Get MC MAC Address Control Response payload must be at least 8 bytes")
    response_code, reason_code, address_count = unpack("!HHB", payload_bytes[:5])
    if payload_bytes[5:8] != b"\x00\x00\x00":
        raise ValidationError("Get MC MAC Address Control Response reserved fields must be zero")
    expected_length = 8 + address_count * 6
    if len(payload_bytes) != expected_length:
        raise ValidationError("Get MC MAC Address Control Response payload length does not match address count")
    mac_address_bytes = payload_bytes[8:]
    mac_addresses = tuple(
        mac_address_bytes[index : index + 6]
        for index in range(0, len(mac_address_bytes), 6)
    )
    return GetMcMacAddressResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        address_count=address_count,
        mac_addresses=mac_addresses,
    )


def _encode_iana_enterprise_number(value):
    return value.value.to_bytes(4, "big")


def _decode_iana_enterprise_number(data):
    return IanaEnterpriseNumber(int.from_bytes(data, "big"))


def _encode_link_status_change_aen(aen, checksum_override):
    return _encode_aen(
        aen,
        AenType.LINK_STATUS_CHANGE,
        pack(
        "!II",
        aen.link_status.raw,
        aen.oem_link_status,
        ),
        checksum_override,
    )


def _encode_aen(aen, aen_type, aen_body, checksum_override):
    body = b"\x00\x00\x00" + bytes([aen_type]) + aen_body
    header = _build_header(aen.instance_id, 0xFF, aen.package_id, aen.channel_id, len(body))
    return _append_checksum(header, body, checksum_override)


def _decode_link_status_change_aen(package_id, channel_id, instance_id, aen_body):
    if len(aen_body) != 8:
        raise ValidationError("Link Status Change AEN body must be 8 bytes")
    link_status, oem_link_status = unpack("!II", aen_body)
    return LinkStatusChangeAen(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        link_status=LinkStatusFlags(link_status),
        oem_link_status=oem_link_status,
    )


def _decode_configuration_required_aen(package_id, channel_id, instance_id, aen_body):
    if aen_body:
        raise ValidationError("Configuration Required AEN body must be empty")
    return ConfigurationRequiredAen(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
    )


def _decode_host_driver_status_change_aen(package_id, channel_id, instance_id, aen_body):
    if len(aen_body) != 4:
        raise ValidationError("Host Network Controller Driver Status Change AEN body must be 4 bytes")
    (host_driver_status,) = unpack("!I", aen_body)
    return HostNetworkControllerDriverStatusChangeAen(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        host_driver_status=HostDriverStatusFlags(host_driver_status),
    )


def _decode_get_version_id_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 40:
        raise ValidationError("Get Version ID Control Response payload must be 40 bytes")
    (
        response_code,
        reason_code,
        major,
        minor,
        update,
        alpha1,
        alpha2,
        firmware_name,
        firmware_version,
        pci_vendor_id,
        pci_device_id,
        pci_subsystem_vendor_id,
        pci_subsystem_id,
        manufacturer_id,
    ) = unpack("!HHBBBB3xB12sIHHHHI", payload_bytes)
    return GetVersionIdResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        major=major,
        minor=minor,
        update=update,
        alpha1=alpha1,
        alpha2=alpha2,
        firmware_name=firmware_name.rstrip(b"\x00"),
        firmware_version=firmware_version,
        pci_vendor_id=pci_vendor_id,
        pci_device_id=pci_device_id,
        pci_subsystem_vendor_id=pci_subsystem_vendor_id,
        pci_subsystem_id=pci_subsystem_id,
        manufacturer_id=manufacturer_id,
    )


def _decode_simple_response(
    model,
    name,
    package_id,
    channel_id,
    instance_id,
    payload_bytes,
    *,
    strict=True,
    diagnostics=None,
):
    if len(payload_bytes) < 4:
        raise ValidationError("%s Control Response payload must be 4 bytes" % name)
    if len(payload_bytes) != 4:
        if strict:
            raise ValidationError("%s Control Response payload must be 4 bytes" % name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", payload_bytes[:4])
    return model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
    )


def _decode_single_byte_command(
    model,
    command_name,
    value_name,
    package_id,
    channel_id,
    instance_id,
    payload_bytes,
    *,
    strict=True,
    diagnostics=None,
):
    if len(payload_bytes) < 4:
        raise ValidationError("%s Control Command payload must be 4 bytes" % command_name)
    if len(payload_bytes) != 4:
        if strict:
            raise ValidationError("%s Control Command payload must be 4 bytes" % command_name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if payload_bytes[:3] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("%s Control Command reserved fields must be zero" % command_name)
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    return model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        **{value_name: payload_bytes[3]}
    )


def _decode_u32_command(
    model,
    command_name,
    package_id,
    channel_id,
    instance_id,
    payload_bytes,
    *,
    strict=True,
    diagnostics=None,
):
    if len(payload_bytes) < 4:
        raise ValidationError("%s Control Command payload must be 4 bytes" % command_name)
    if len(payload_bytes) != 4:
        if strict:
            raise ValidationError("%s Control Command payload must be 4 bytes" % command_name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    (mode,) = unpack("!I", payload_bytes[:4])
    return model(package_id, channel_id, instance_id, mode)


def _decode_get_capabilities_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 32:
        raise ValidationError("Get Capabilities Control Response payload must be 32 bytes")
    (
        response_code,
        reason_code,
        capabilities,
        broadcast_filter_capabilities,
        multicast_filter_capabilities,
        buffering_capabilities,
        aen_control_support,
        vlan_filter_count,
        mixed_filter_count,
        multicast_filter_count,
        unicast_filter_count,
        vlan_mode,
        channel_count,
    ) = unpack("!HHIIIIIBBBB2xBB", payload_bytes)
    return GetCapabilitiesResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        capabilities=capabilities,
        broadcast_filter_capabilities=broadcast_filter_capabilities,
        multicast_filter_capabilities=multicast_filter_capabilities,
        buffering_capabilities=buffering_capabilities,
        aen_control_support=aen_control_support,
        vlan_filter_count=vlan_filter_count,
        mixed_filter_count=mixed_filter_count,
        multicast_filter_count=multicast_filter_count,
        unicast_filter_count=unicast_filter_count,
        vlan_mode=vlan_mode,
        channel_count=channel_count,
    )


def _decode_get_link_status_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 16:
        raise ValidationError("Get Link Status Control Response payload must be 16 bytes")
    response_code, reason_code, link_status, other_indications, oem_link_status = unpack(
        "!HHIII", payload_bytes
    )
    return GetLinkStatusResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        link_status=LinkStatusFlags(link_status),
        other_indications=other_indications,
        oem_link_status=oem_link_status,
    )


def _decode_set_vlan_filter_command(package_id, channel_id, instance_id, payload_bytes, *, strict=True, diagnostics=None):
    if len(payload_bytes) < 8:
        raise ValidationError("Set VLAN Filter Control Command payload must be 8 bytes")
    if len(payload_bytes) != 8:
        if strict:
            raise ValidationError("Set VLAN Filter Control Command payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    reserved, vlan_id, reserved1, filter_index, enable = unpack("!HHHBB", payload_bytes[:8])
    if reserved != 0 or reserved1 != 0:
        if strict:
            raise ValidationError("Set VLAN Filter Control Command reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    return SetVlanFilterCommand(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        vlan_id=vlan_id,
        filter_index=filter_index,
        enable=enable,
    )


def _decode_set_mac_address_command(package_id, channel_id, instance_id, payload_bytes, *, strict=True, diagnostics=None):
    if len(payload_bytes) < 8:
        raise ValidationError("Set MAC Address Control Command payload must be 8 bytes")
    if len(payload_bytes) != 8:
        if strict:
            raise ValidationError("Set MAC Address Control Command payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    return SetMacAddressCommand(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        mac_address=payload_bytes[:6],
        mac_address_index=payload_bytes[6],
        address_type_and_operation=payload_bytes[7],
    )


def _decode_get_controller_packet_statistics_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 204:
        raise ValidationError("Get Controller Packet Statistics Control Response payload must be 204 bytes")
    unpacked = unpack("!HH" + "Q" * 9 + "I" * 28 + "Q" + "I" * 2, payload_bytes)
    response_code, reason_code = unpacked[:2]
    counters = dict(zip(_CONTROLLER_PACKET_STATISTICS_FIELDS, unpacked[2:]))
    return GetControllerPacketStatisticsResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        **counters,
    )


def _decode_get_ncsi_statistics_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 32:
        raise ValidationError("Get NC-SI Statistics Control Response payload must be 32 bytes")
    unpacked = unpack("!HH" + "I" * 7, payload_bytes)
    response_code, reason_code = unpacked[:2]
    counters = dict(zip(_NCSI_STATISTICS_FIELDS, unpacked[2:]))
    return GetNcsiStatisticsResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        **counters,
    )


def _decode_get_ncsi_pass_through_statistics_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 40:
        raise ValidationError("Get NC-SI Pass-through Statistics Control Response payload must be 40 bytes")
    unpacked = unpack("!HH" + "I" * 9, payload_bytes)
    response_code, reason_code = unpacked[:2]
    counters = dict(zip(_NCSI_PASS_THROUGH_STATISTICS_FIELDS, unpacked[2:]))
    return GetNcsiPassThroughStatisticsResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        **counters,
    )


def _decode_get_package_status_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 8:
        raise ValidationError("Get Package Status Control Response payload must be 8 bytes")
    response_code, reason_code, hardware_arbitration_status = unpack("!HHI", payload_bytes)
    return GetPackageStatusResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        hardware_arbitration_status=hardware_arbitration_status,
    )


def _decode_get_parameters_response(package_id, channel_id, instance_id, payload_bytes):
    fixed_length = 32
    if len(payload_bytes) < fixed_length:
        raise ValidationError("Get Parameters Control Response payload must be at least 32 bytes")
    (
        response_code,
        reason_code,
        mac_address_count,
        mac_address_enable_flags,
        vlan_tag_count,
        vlan_tag_enable_flags,
        link_mode,
        broadcast_filter_mode,
        valid_modes,
        vlan_mode,
        flow_control_mode,
        aen_control_mode,
    ) = unpack("!HHB2xBBxHIIIBB2xI", payload_bytes[:fixed_length])
    list_length = mac_address_count * 6 + vlan_tag_count * 2
    if len(payload_bytes) != fixed_length + list_length:
        raise ValidationError("Get Parameters Control Response payload length does not match list counts")
    list_bytes = payload_bytes[fixed_length:]
    mac_addresses = tuple(
        list_bytes[index : index + 6]
        for index in range(0, mac_address_count * 6, 6)
    )
    vlan_offset = mac_address_count * 6
    vlan_tags = tuple(
        unpack("!H", list_bytes[index : index + 2])[0]
        for index in range(vlan_offset, vlan_offset + vlan_tag_count * 2, 2)
    )
    return GetParametersResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        mac_address_count=mac_address_count,
        mac_address_enable_flags=mac_address_enable_flags,
        vlan_tag_count=vlan_tag_count,
        vlan_tag_enable_flags=vlan_tag_enable_flags,
        link_mode=link_mode,
        broadcast_filter_mode=broadcast_filter_mode,
        valid_modes=valid_modes,
        vlan_mode=vlan_mode,
        flow_control_mode=flow_control_mode,
        aen_control_mode=aen_control_mode,
        mac_addresses=mac_addresses,
        vlan_tags=vlan_tags,
    )


def _build_header(instance_id, packet_type, package_id, channel_id, payload_length):
    channel_byte = (package_id.value << 5) | channel_id.value
    return pack(
        "!BBBBBBHII",
        0,
        REVISION,
        0,
        instance_id.value,
        int(packet_type),
        channel_byte,
        payload_length,
        0,
        0,
    )


def _append_checksum(header, body, checksum_override):
    padding = b"\x00" * (_align4(len(body)) - len(body))
    checksum = _validate_checksum_override(checksum_override)
    if checksum is None:
        checksum = _calculate_checksum(header + body)
    return header + body + padding + checksum.to_bytes(CHECKSUM_LENGTH, "big")


def _validate_checksum_override(value):
    if value is None:
        return None
    if not 0 <= value <= 0xFFFFFFFF:
        raise EncodeError("checksum_override must be in range 0..0xffffffff")
    return value


def _validate_byte(name, value):
    if not 0 <= value <= 0xFF:
        raise EncodeError("%s must be in range 0..255" % name)
    return value


def _calculate_checksum(data):
    if len(data) % 2:
        data += b"\x00"
    total = 0
    for index in range(0, len(data), 2):
        total = (total + int.from_bytes(data[index : index + 2], "big")) & 0xFFFFFFFF
    return ((~total + 1) & 0xFFFFFFFF)


def _align4(value):
    return (value + 3) & ~3


_CONTROLLER_PACKET_STATISTICS_FIELDS = (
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

_NCSI_STATISTICS_FIELDS = (
    "rx_commands",
    "dropped_commands",
    "command_type_errors",
    "command_checksum_errors",
    "rx_packets",
    "tx_packets",
    "tx_aen_packets",
)

_NCSI_PASS_THROUGH_STATISTICS_FIELDS = (
    "tx_packets",
    "tx_dropped_packets",
    "tx_channel_errors",
    "tx_undersize_errors",
    "rx_packets",
    "rx_dropped_packets",
    "rx_channel_errors",
    "rx_undersize_errors",
    "rx_oversize_errors",
)
