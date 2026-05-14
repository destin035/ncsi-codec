from dataclasses import dataclass, field
from enum import IntEnum
from typing import Tuple, Union


class PacketType(IntEnum):
    CLEAR_INITIAL_STATE_COMMAND = 0x00
    CLEAR_INITIAL_STATE_RESPONSE = 0x80
    SELECT_PACKAGE_COMMAND = 0x01
    SELECT_PACKAGE_RESPONSE = 0x81
    DESELECT_PACKAGE_COMMAND = 0x02
    DESELECT_PACKAGE_RESPONSE = 0x82
    ENABLE_CHANNEL_COMMAND = 0x03
    ENABLE_CHANNEL_RESPONSE = 0x83
    DISABLE_CHANNEL_COMMAND = 0x04
    DISABLE_CHANNEL_RESPONSE = 0x84
    RESET_CHANNEL_COMMAND = 0x05
    RESET_CHANNEL_RESPONSE = 0x85
    ENABLE_CHANNEL_NETWORK_TX_COMMAND = 0x06
    ENABLE_CHANNEL_NETWORK_TX_RESPONSE = 0x86
    DISABLE_CHANNEL_NETWORK_TX_COMMAND = 0x07
    DISABLE_CHANNEL_NETWORK_TX_RESPONSE = 0x87
    AEN_ENABLE_COMMAND = 0x08
    AEN_ENABLE_RESPONSE = 0x88
    SET_LINK_COMMAND = 0x09
    SET_LINK_RESPONSE = 0x89
    GET_LINK_STATUS_COMMAND = 0x0A
    GET_LINK_STATUS_RESPONSE = 0x8A
    SET_VLAN_FILTER_COMMAND = 0x0B
    SET_VLAN_FILTER_RESPONSE = 0x8B
    ENABLE_VLAN_COMMAND = 0x0C
    ENABLE_VLAN_RESPONSE = 0x8C
    DISABLE_VLAN_COMMAND = 0x0D
    DISABLE_VLAN_RESPONSE = 0x8D
    SET_MAC_ADDRESS_COMMAND = 0x0E
    SET_MAC_ADDRESS_RESPONSE = 0x8E
    ENABLE_BROADCAST_FILTERING_COMMAND = 0x10
    ENABLE_BROADCAST_FILTERING_RESPONSE = 0x90
    DISABLE_BROADCAST_FILTERING_COMMAND = 0x11
    DISABLE_BROADCAST_FILTERING_RESPONSE = 0x91
    ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND = 0x12
    ENABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE = 0x92
    DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND = 0x13
    DISABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE = 0x93
    SET_NCSI_FLOW_CONTROL_COMMAND = 0x14
    SET_NCSI_FLOW_CONTROL_RESPONSE = 0x94
    GET_VERSION_ID_COMMAND = 0x15
    GET_VERSION_ID_RESPONSE = 0x95
    GET_CAPABILITIES_COMMAND = 0x16
    GET_CAPABILITIES_RESPONSE = 0x96
    GET_PARAMETERS_COMMAND = 0x17
    GET_PARAMETERS_RESPONSE = 0x97
    GET_CONTROLLER_PACKET_STATISTICS_COMMAND = 0x18
    GET_CONTROLLER_PACKET_STATISTICS_RESPONSE = 0x98
    GET_NCSI_STATISTICS_COMMAND = 0x19
    GET_NCSI_STATISTICS_RESPONSE = 0x99
    GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND = 0x1A
    GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE = 0x9A
    GET_PACKAGE_STATUS_COMMAND = 0x1B
    GET_PACKAGE_STATUS_RESPONSE = 0x9B
    OEM_COMMAND = 0x50
    OEM_RESPONSE = 0xD0
    PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND = 0x51
    PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE = 0xD1
    GET_PACKAGE_UUID_COMMAND = 0x52
    GET_PACKAGE_UUID_RESPONSE = 0xD2
    QUERY_PENDING_NC_PLDM_REQUEST_COMMAND = 0x56
    QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE = 0xD6
    SEND_NC_PLDM_REPLY_COMMAND = 0x57
    SEND_NC_PLDM_REPLY_RESPONSE = 0xD7
    GET_MC_MAC_ADDRESS_COMMAND = 0x58
    GET_MC_MAC_ADDRESS_RESPONSE = 0xD8


@dataclass(frozen=True)
class PackageId:
    value: int

    def __post_init__(self):
        if not 0 <= self.value <= 0x7:
            raise ValueError("PackageId must be in range 0..7")


@dataclass(frozen=True)
class ChannelId:
    value: int

    def __post_init__(self):
        if not 0 <= self.value <= 0x1F:
            raise ValueError("ChannelId must be in range 0..31")


@dataclass(frozen=True)
class InstanceId:
    value: int

    def __post_init__(self):
        if not 0 <= self.value <= 0xFF:
            raise ValueError("InstanceId must be in range 0..255")


@dataclass(frozen=True)
class IanaEnterpriseNumber:
    value: int

    def __post_init__(self):
        if not 0 <= self.value <= 0xFFFFFF:
            raise ValueError("IanaEnterpriseNumber must be in range 0..0xffffff")


@dataclass(frozen=True)
class WireChecksum:
    value: int
    calculated: int
    valid: bool


@dataclass(frozen=True)
class ResponseResult:
    code: int
    reason: int


@dataclass(frozen=True)
class Bitfield:
    raw: int
    known_flags: Tuple[str, ...]
    unknown_mask: int


@dataclass(frozen=True)
class LinkStatusFlags:
    raw: int

    @property
    def known_flags(self):
        flags = []
        if self.raw & 0x00000001:
            flags.append("link_up")
        return tuple(flags)

    @property
    def unknown_mask(self):
        return self.raw & ~0x00000001


@dataclass(frozen=True)
class AenModeFlags:
    raw: int

    @property
    def known_flags(self):
        flags = []
        if self.raw & 0x00000001:
            flags.append("link_status_change")
        if self.raw & 0x00000002:
            flags.append("configuration_required")
        if self.raw & 0x00000004:
            flags.append("host_driver_status_change")
        return tuple(flags)

    @property
    def unknown_mask(self):
        return self.raw & ~0x00000007


@dataclass(frozen=True)
class HostDriverStatusFlags:
    raw: int

    @property
    def known_flags(self):
        flags = []
        if self.raw & 0x00000001:
            flags.append("host_driver_ready")
        return tuple(flags)

    @property
    def unknown_mask(self):
        return self.raw & ~0x00000001


class AenType(IntEnum):
    LINK_STATUS_CHANGE = 0x00
    CONFIGURATION_REQUIRED = 0x01
    HOST_NETWORK_CONTROLLER_DRIVER_STATUS_CHANGE = 0x02


@dataclass(frozen=True)
class ClearInitialStateCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SelectPackageCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    hardware_arbitration: int


@dataclass(frozen=True)
class DeselectPackageCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class EnableChannelCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class DisableChannelCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    allow_link_down: int


@dataclass(frozen=True)
class ResetChannelCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SetLinkCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    link_mode: int
    oem_link_mode: int


@dataclass(frozen=True)
class EnableChannelNetworkTxCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class DisableChannelNetworkTxCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class AenEnableCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mc_id: int
    mode: AenModeFlags


@dataclass(frozen=True)
class GetLinkStatusCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SetVlanFilterCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    vlan_id: int
    filter_index: int
    enable: int


@dataclass(frozen=True)
class EnableVlanCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mode: int


@dataclass(frozen=True)
class DisableVlanCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SetMacAddressCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mac_address: bytes
    mac_address_index: int
    address_type_and_operation: int


@dataclass(frozen=True)
class EnableBroadcastFilteringCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mode: int


@dataclass(frozen=True)
class DisableBroadcastFilteringCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class EnableGlobalMulticastFilteringCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mode: int


@dataclass(frozen=True)
class DisableGlobalMulticastFilteringCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SetNcsiFlowControlCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mode: int


@dataclass(frozen=True)
class GetControllerPacketStatisticsCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetNcsiStatisticsCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetNcsiPassThroughStatisticsCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetPackageStatusCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetPackageUuidCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetMcMacAddressCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetVersionIdCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetCapabilitiesCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class GetParametersCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class OemControlCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    iana_enterprise_number: IanaEnterpriseNumber
    raw_body: bytes


@dataclass(frozen=True)
class PldmRequestOverNcsiOverRbtCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    opaque_body: bytes


@dataclass(frozen=True)
class QueryPendingNcPldmRequestCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class SendNcPldmReplyCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    opaque_body: bytes


@dataclass(frozen=True)
class ClearInitialStateResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class SelectPackageResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DeselectPackageResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class EnableChannelResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DisableChannelResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class ResetChannelResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class SetLinkResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class GetLinkStatusResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    link_status: LinkStatusFlags
    other_indications: int
    oem_link_status: int
    response_result: ResponseResult = field(default=ResponseResult(0, 0), compare=False)


@dataclass(frozen=True)
class SetVlanFilterResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class EnableVlanResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DisableVlanResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class SetMacAddressResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class EnableBroadcastFilteringResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DisableBroadcastFilteringResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class EnableGlobalMulticastFilteringResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DisableGlobalMulticastFilteringResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class SetNcsiFlowControlResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class EnableChannelNetworkTxResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class DisableChannelNetworkTxResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class AenEnableResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult


@dataclass(frozen=True)
class GetControllerPacketStatisticsResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    counter_cleared: int
    rx_bytes: int
    tx_bytes: int
    rx_unicast_packets: int
    rx_multicast_packets: int
    rx_broadcast_packets: int
    tx_unicast_packets: int
    tx_multicast_packets: int
    tx_broadcast_packets: int
    fcs_errors: int
    alignment_errors: int
    false_carrier_detections: int
    rx_runt_packets: int
    rx_jabber_packets: int
    rx_pause_xon_frames: int
    rx_pause_xoff_frames: int
    tx_pause_xon_frames: int
    tx_pause_xoff_frames: int
    tx_single_collision_frames: int
    tx_multiple_collision_frames: int
    tx_late_collision_frames: int
    tx_excessive_collision_frames: int
    rx_control_frames: int
    rx_64_byte_frames: int
    rx_65_to_127_byte_frames: int
    rx_128_to_255_byte_frames: int
    rx_256_to_511_byte_frames: int
    rx_512_to_1023_byte_frames: int
    rx_1024_to_1522_byte_frames: int
    rx_1523_to_9022_byte_frames: int
    tx_64_byte_frames: int
    tx_65_to_127_byte_frames: int
    tx_128_to_255_byte_frames: int
    tx_256_to_511_byte_frames: int
    tx_512_to_1023_byte_frames: int
    tx_1024_to_1522_byte_frames: int
    tx_1523_to_9022_byte_frames: int
    rx_valid_bytes: int
    rx_error_runt_packets: int
    rx_error_jabber_packets: int


@dataclass(frozen=True)
class GetNcsiStatisticsResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    rx_commands: int
    dropped_commands: int
    command_type_errors: int
    command_checksum_errors: int
    rx_packets: int
    tx_packets: int
    tx_aen_packets: int


@dataclass(frozen=True)
class GetNcsiPassThroughStatisticsResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    tx_packets: int
    tx_dropped_packets: int
    tx_channel_errors: int
    tx_undersize_errors: int
    rx_packets: int
    rx_dropped_packets: int
    rx_channel_errors: int
    rx_undersize_errors: int
    rx_oversize_errors: int


@dataclass(frozen=True)
class GetPackageStatusResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    hardware_arbitration_status: int
    response_result: ResponseResult = field(default=ResponseResult(0, 0), compare=False)


@dataclass(frozen=True)
class GetPackageUuidResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    uuid: bytes


@dataclass(frozen=True)
class GetMcMacAddressResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    mac_addresses: Tuple[bytes, ...]
    response_result: ResponseResult = field(default=ResponseResult(0, 0), compare=False)


@dataclass(frozen=True)
class PldmRequestOverNcsiOverRbtResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    opaque_body: bytes


@dataclass(frozen=True)
class QueryPendingNcPldmRequestResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    opaque_body: bytes


@dataclass(frozen=True)
class SendNcPldmReplyResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    pending_request: int


@dataclass(frozen=True)
class GetVersionIdResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    major: int
    minor: int
    update: int
    alpha1: int
    alpha2: int
    firmware_name: bytes
    firmware_version: int
    pci_vendor_id: int
    pci_device_id: int
    pci_subsystem_vendor_id: int
    pci_subsystem_id: int
    manufacturer_id: int


@dataclass(frozen=True)
class GetCapabilitiesResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    capabilities: int
    broadcast_filter_capabilities: int
    multicast_filter_capabilities: int
    buffering_capabilities: int
    aen_control_support: int
    vlan_filter_count: int
    mixed_filter_count: int
    multicast_filter_count: int
    unicast_filter_count: int
    vlan_mode: int
    channel_count: int


@dataclass(frozen=True)
class GetParametersResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    mac_address_enable_flags: int
    vlan_tag_enable_flags: int
    link_mode: int
    broadcast_filter_mode: int
    valid_modes: int
    vlan_mode: int
    flow_control_mode: int
    aen_control_mode: int
    mac_addresses: Tuple[bytes, ...]
    vlan_tags: Tuple[int, ...]

    @property
    def mac_address_count(self):
        return len(self.mac_addresses)

    @property
    def vlan_tag_count(self):
        return len(self.vlan_tags)


@dataclass(frozen=True)
class OemControlResponse:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    response_result: ResponseResult
    iana_enterprise_number: IanaEnterpriseNumber
    raw_body: bytes


@dataclass(frozen=True)
class LinkStatusChangeAen:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    link_status: LinkStatusFlags
    oem_link_status: int


@dataclass(frozen=True)
class ConfigurationRequiredAen:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


@dataclass(frozen=True)
class HostNetworkControllerDriverStatusChangeAen:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    host_driver_status: HostDriverStatusFlags


@dataclass(frozen=True)
class RawPayload:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    packet_type: int
    name: str
    raw_body: bytes
    response_result: ResponseResult = None
    aen_type: int = None


Payload = Union[
    ClearInitialStateCommand,
    SelectPackageCommand,
    DeselectPackageCommand,
    EnableChannelCommand,
    DisableChannelCommand,
    ResetChannelCommand,
    SetLinkCommand,
    EnableChannelNetworkTxCommand,
    DisableChannelNetworkTxCommand,
    AenEnableCommand,
    GetLinkStatusCommand,
    SetVlanFilterCommand,
    EnableVlanCommand,
    DisableVlanCommand,
    SetMacAddressCommand,
    EnableBroadcastFilteringCommand,
    DisableBroadcastFilteringCommand,
    EnableGlobalMulticastFilteringCommand,
    DisableGlobalMulticastFilteringCommand,
    SetNcsiFlowControlCommand,
    GetControllerPacketStatisticsCommand,
    GetNcsiStatisticsCommand,
    GetNcsiPassThroughStatisticsCommand,
    GetPackageStatusCommand,
    GetPackageUuidCommand,
    GetMcMacAddressCommand,
    GetVersionIdCommand,
    GetCapabilitiesCommand,
    GetParametersCommand,
    OemControlCommand,
    PldmRequestOverNcsiOverRbtCommand,
    QueryPendingNcPldmRequestCommand,
    SendNcPldmReplyCommand,
    ClearInitialStateResponse,
    SelectPackageResponse,
    DeselectPackageResponse,
    EnableChannelResponse,
    DisableChannelResponse,
    ResetChannelResponse,
    SetLinkResponse,
    GetLinkStatusResponse,
    SetVlanFilterResponse,
    EnableVlanResponse,
    DisableVlanResponse,
    SetMacAddressResponse,
    EnableBroadcastFilteringResponse,
    DisableBroadcastFilteringResponse,
    EnableGlobalMulticastFilteringResponse,
    DisableGlobalMulticastFilteringResponse,
    SetNcsiFlowControlResponse,
    EnableChannelNetworkTxResponse,
    DisableChannelNetworkTxResponse,
    AenEnableResponse,
    GetControllerPacketStatisticsResponse,
    GetNcsiStatisticsResponse,
    GetNcsiPassThroughStatisticsResponse,
    GetPackageStatusResponse,
    GetPackageUuidResponse,
    GetMcMacAddressResponse,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestResponse,
    SendNcPldmReplyResponse,
    GetVersionIdResponse,
    GetCapabilitiesResponse,
    GetParametersResponse,
    OemControlResponse,
    LinkStatusChangeAen,
    ConfigurationRequiredAen,
    HostNetworkControllerDriverStatusChangeAen,
    RawPayload,
]


@dataclass(frozen=True)
class DecodedPayload:
    payload: Payload
    raw: bytes
    wire_checksum: WireChecksum
    diagnostics: Tuple[str, ...] = ()
    trailing_bytes: bytes = b""
    response_result: ResponseResult = None
