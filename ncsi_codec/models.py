from dataclasses import dataclass
from enum import IntEnum
from typing import Tuple, Union


class PacketType(IntEnum):
    GET_VERSION_ID_COMMAND = 0x15
    GET_VERSION_ID_RESPONSE = 0x95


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
class GetVersionIdCommand:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId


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
class RawPayload:
    package_id: PackageId
    channel_id: ChannelId
    instance_id: InstanceId
    packet_type: int
    name: str
    raw_body: bytes
    response_result: ResponseResult = None
    aen_type: int = None


Payload = Union[GetVersionIdCommand, GetVersionIdResponse, RawPayload]


@dataclass(frozen=True)
class DecodedPayload:
    payload: Payload
    raw: bytes
    wire_checksum: WireChecksum
    diagnostics: Tuple[str, ...] = ()
    trailing_bytes: bytes = b""
