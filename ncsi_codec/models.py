from dataclasses import dataclass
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
    GET_VERSION_ID_COMMAND = 0x15
    GET_VERSION_ID_RESPONSE = 0x95
    GET_CAPABILITIES_COMMAND = 0x16
    GET_CAPABILITIES_RESPONSE = 0x96
    GET_PARAMETERS_COMMAND = 0x17
    GET_PARAMETERS_RESPONSE = 0x97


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
    response_result: ResponseResult
    link_status: LinkStatusFlags
    other_indications: int
    oem_link_status: int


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
    mac_address_count: int
    mac_address_enable_flags: int
    vlan_tag_count: int
    vlan_tag_enable_flags: int
    link_mode: int
    broadcast_filter_mode: int
    valid_modes: int
    vlan_mode: int
    flow_control_mode: int
    aen_control_mode: int
    mac_address: bytes
    vlan_tag: int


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
    GetVersionIdCommand,
    GetCapabilitiesCommand,
    GetParametersCommand,
    ClearInitialStateResponse,
    SelectPackageResponse,
    DeselectPackageResponse,
    EnableChannelResponse,
    DisableChannelResponse,
    ResetChannelResponse,
    SetLinkResponse,
    GetLinkStatusResponse,
    EnableChannelNetworkTxResponse,
    DisableChannelNetworkTxResponse,
    AenEnableResponse,
    GetVersionIdResponse,
    GetCapabilitiesResponse,
    GetParametersResponse,
    RawPayload,
]


@dataclass(frozen=True)
class DecodedPayload:
    payload: Payload
    raw: bytes
    wire_checksum: WireChecksum
    diagnostics: Tuple[str, ...] = ()
    trailing_bytes: bytes = b""
