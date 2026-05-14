from dataclasses import dataclass
from struct import pack, unpack
from typing import Callable, Tuple

from .errors import EncodeError, ValidationError
from .models import (
    AenEnableResponse,
    ClearInitialStateCommand,
    ClearInitialStateResponse,
    DeselectPackageCommand,
    DeselectPackageResponse,
    DisableBroadcastFilteringResponse,
    DisableChannelNetworkTxResponse,
    DisableChannelResponse,
    DisableGlobalMulticastFilteringResponse,
    DisableVlanResponse,
    EnableBroadcastFilteringResponse,
    EnableChannelCommand,
    EnableChannelNetworkTxResponse,
    EnableChannelResponse,
    EnableGlobalMulticastFilteringResponse,
    EnableVlanResponse,
    GetVersionIdCommand,
    GetVersionIdResponse,
    PacketType,
    ResponseResult,
    ResetChannelResponse,
    SelectPackageResponse,
    SetLinkResponse,
    SetMacAddressResponse,
    SetNcsiFlowControlResponse,
    SetVlanFilterResponse,
)


@dataclass(frozen=True)
class BodyField:
    name: str
    width: int
    reserved: bool = False


@dataclass(frozen=True)
class EncodeParameter:
    option: str
    dest: str
    value_type: str = "int"


@dataclass(frozen=True)
class PayloadDescriptor:
    model: type
    packet_type: PacketType
    kind: str
    name: str
    cli_name: str
    body_fields: Tuple[BodyField, ...]
    encode_parameters: Tuple[EncodeParameter, ...]
    _encode_body: Callable
    _decode_body: Callable
    _to_json: Callable
    _human_body_lines: Callable

    @property
    def body_length(self):
        return sum(field.width for field in self.body_fields)

    def encode_body(self, payload):
        return self._encode_body(self, payload)

    def decode_body(
        self,
        package_id,
        channel_id,
        instance_id,
        body,
        *,
        strict=True,
        diagnostics=None,
    ):
        return self._decode_body(
            self,
            package_id,
            channel_id,
            instance_id,
            body,
            strict=strict,
            diagnostics=diagnostics,
        )

    def to_json(self, payload):
        return self._to_json(self, payload)

    def human_header(self):
        if self.kind == "control_command":
            return "Control Command: %s" % self.name
        if self.kind == "control_response":
            return "Control Response: %s" % self.name
        return self.name

    def human_body_lines(self, payload):
        return self._human_body_lines(self, payload)


def descriptor_for_model(model):
    return _DESCRIPTORS_BY_MODEL[model]


def descriptor_for_model_or_none(model):
    return _DESCRIPTORS_BY_MODEL.get(model)


def descriptor_for_packet_type(packet_type):
    return _DESCRIPTORS_BY_PACKET_TYPE[int(packet_type)]


def descriptor_for_packet_type_or_none(packet_type):
    return _DESCRIPTORS_BY_PACKET_TYPE.get(int(packet_type))


def descriptors():
    return tuple(_DESCRIPTORS)


def _encode_empty_body(_descriptor, _payload):
    return b""


def _decode_empty_command_body(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    if body:
        if strict:
            raise ValidationError("%s Control Command payload must be empty" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    return descriptor.model(package_id, channel_id, instance_id)


def _decode_get_version_id_command_body(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    if body:
        if strict:
            raise ValidationError("Get Version ID Control Command payload must be empty")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    return descriptor.model(package_id, channel_id, instance_id)


def _encode_simple_response_body(_descriptor, payload):
    return pack("!HH", payload.response_result.code, payload.response_result.reason)


def _decode_simple_response_body(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    if len(body) < descriptor.body_length:
        raise ValidationError("%s Control Response payload must be 4 bytes" % descriptor.name)
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("%s Control Response payload must be 4 bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", body[:4])
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
    )


def _encode_get_version_id_response_body(_descriptor, payload):
    firmware_name = payload.firmware_name
    if len(firmware_name) > 12:
        raise EncodeError("firmware_name must be at most 12 bytes")
    return pack(
        "!HHBBBB3xB12sIHHHHI",
        payload.response_result.code,
        payload.response_result.reason,
        payload.major,
        payload.minor,
        payload.update,
        payload.alpha1,
        payload.alpha2,
        firmware_name.ljust(12, b"\x00"),
        payload.firmware_version,
        payload.pci_vendor_id,
        payload.pci_device_id,
        payload.pci_subsystem_vendor_id,
        payload.pci_subsystem_id,
        payload.manufacturer_id,
    )


def _decode_get_version_id_response_body(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    if len(body) != descriptor.body_length:
        raise ValidationError("Get Version ID Control Response payload must be 40 bytes")
    if body[8:11] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("Get Version ID Control Response reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved response fields")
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
    ) = unpack("!HHBBBB3xB12sIHHHHI", body)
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


def _command_to_json(descriptor, _payload):
    return {"kind": descriptor.kind, "name": descriptor.name}


def _simple_response_to_json(descriptor, payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "response_result": {
            "code": payload.response_result.code,
            "reason": payload.response_result.reason,
        },
    }


def _empty_human_body_lines(_descriptor, _payload):
    return []


def _simple_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
    ]


def _get_version_id_response_to_json(descriptor, payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "response_result": {
            "code": payload.response_result.code,
            "reason": payload.response_result.reason,
        },
        "version": {
            "major": payload.major,
            "minor": payload.minor,
            "update": payload.update,
            "alpha1": payload.alpha1,
            "alpha2": payload.alpha2,
        },
        "firmware_name_hex": payload.firmware_name.hex(),
        "firmware_version": payload.firmware_version,
        "pci_vendor_id": payload.pci_vendor_id,
        "pci_device_id": payload.pci_device_id,
        "pci_subsystem_vendor_id": payload.pci_subsystem_vendor_id,
        "pci_subsystem_id": payload.pci_subsystem_id,
        "manufacturer_id": payload.manufacturer_id,
    }


def _get_version_id_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Version: %d.%d.%d" % (payload.major, payload.minor, payload.update),
        "Firmware Name: %s" % payload.firmware_name.decode("ascii", "replace"),
        "Firmware Version: 0x%08x" % payload.firmware_version,
        "Manufacturer ID: %d" % payload.manufacturer_id,
    ]


def _empty_command_descriptor(model, packet_type, name, cli_name):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_command",
        name=name,
        cli_name=cli_name,
        body_fields=(),
        encode_parameters=(),
        _encode_body=_encode_empty_body,
        _decode_body=_decode_empty_command_body,
        _to_json=_command_to_json,
        _human_body_lines=_empty_human_body_lines,
    )


def _simple_response_descriptor(model, packet_type, name, cli_name):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_response",
        name=name,
        cli_name=cli_name,
        body_fields=(
            BodyField("response_code", 2),
            BodyField("reason_code", 2),
        ),
        encode_parameters=(
            EncodeParameter("--response-code", "response_code"),
            EncodeParameter("--reason-code", "reason_code"),
        ),
        _encode_body=_encode_simple_response_body,
        _decode_body=_decode_simple_response_body,
        _to_json=_simple_response_to_json,
        _human_body_lines=_simple_response_human_body_lines,
    )


CLEAR_INITIAL_STATE_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    ClearInitialStateCommand,
    PacketType.CLEAR_INITIAL_STATE_COMMAND,
    "Clear Initial State",
    "clear-initial-state",
)


DESELECT_PACKAGE_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    DeselectPackageCommand,
    PacketType.DESELECT_PACKAGE_COMMAND,
    "Deselect Package",
    "deselect-package",
)


ENABLE_CHANNEL_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    EnableChannelCommand,
    PacketType.ENABLE_CHANNEL_COMMAND,
    "Enable Channel",
    "enable-channel",
)


GET_VERSION_ID_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=GetVersionIdCommand,
    packet_type=PacketType.GET_VERSION_ID_COMMAND,
    kind="control_command",
    name="Get Version ID",
    cli_name="get-version-id",
    body_fields=(),
    encode_parameters=(),
    _encode_body=_encode_empty_body,
    _decode_body=_decode_get_version_id_command_body,
    _to_json=_command_to_json,
    _human_body_lines=_empty_human_body_lines,
)

GET_VERSION_ID_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=GetVersionIdResponse,
    packet_type=PacketType.GET_VERSION_ID_RESPONSE,
    kind="control_response",
    name="Get Version ID",
    cli_name="get-version-id-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("major", 1),
        BodyField("minor", 1),
        BodyField("update", 1),
        BodyField("alpha1", 1),
        BodyField("reserved", 3, reserved=True),
        BodyField("alpha2", 1),
        BodyField("firmware_name", 12),
        BodyField("firmware_version", 4),
        BodyField("pci_vendor_id", 2),
        BodyField("pci_device_id", 2),
        BodyField("pci_subsystem_vendor_id", 2),
        BodyField("pci_subsystem_id", 2),
        BodyField("manufacturer_id", 4),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--major", "major"),
        EncodeParameter("--minor", "minor"),
        EncodeParameter("--update", "update"),
        EncodeParameter("--alpha1", "alpha1"),
        EncodeParameter("--alpha2", "alpha2"),
        EncodeParameter("--firmware-name-hex", "firmware_name", value_type="hex"),
        EncodeParameter("--firmware-version", "firmware_version"),
        EncodeParameter("--pci-vendor-id", "pci_vendor_id"),
        EncodeParameter("--pci-device-id", "pci_device_id"),
        EncodeParameter("--pci-subsystem-vendor-id", "pci_subsystem_vendor_id"),
        EncodeParameter("--pci-subsystem-id", "pci_subsystem_id"),
        EncodeParameter("--manufacturer-id", "manufacturer_id"),
    ),
    _encode_body=_encode_get_version_id_response_body,
    _decode_body=_decode_get_version_id_response_body,
    _to_json=_get_version_id_response_to_json,
    _human_body_lines=_get_version_id_response_human_body_lines,
)


SIMPLE_RESPONSE_DESCRIPTORS = (
    _simple_response_descriptor(
        ClearInitialStateResponse,
        PacketType.CLEAR_INITIAL_STATE_RESPONSE,
        "Clear Initial State",
        "clear-initial-state-response",
    ),
    _simple_response_descriptor(
        SelectPackageResponse,
        PacketType.SELECT_PACKAGE_RESPONSE,
        "Select Package",
        "select-package-response",
    ),
    _simple_response_descriptor(
        DeselectPackageResponse,
        PacketType.DESELECT_PACKAGE_RESPONSE,
        "Deselect Package",
        "deselect-package-response",
    ),
    _simple_response_descriptor(
        EnableChannelResponse,
        PacketType.ENABLE_CHANNEL_RESPONSE,
        "Enable Channel",
        "enable-channel-response",
    ),
    _simple_response_descriptor(
        DisableChannelResponse,
        PacketType.DISABLE_CHANNEL_RESPONSE,
        "Disable Channel",
        "disable-channel-response",
    ),
    _simple_response_descriptor(
        ResetChannelResponse,
        PacketType.RESET_CHANNEL_RESPONSE,
        "Reset Channel",
        "reset-channel-response",
    ),
    _simple_response_descriptor(
        EnableChannelNetworkTxResponse,
        PacketType.ENABLE_CHANNEL_NETWORK_TX_RESPONSE,
        "Enable Channel Network TX",
        "enable-channel-network-tx-response",
    ),
    _simple_response_descriptor(
        DisableChannelNetworkTxResponse,
        PacketType.DISABLE_CHANNEL_NETWORK_TX_RESPONSE,
        "Disable Channel Network TX",
        "disable-channel-network-tx-response",
    ),
    _simple_response_descriptor(
        AenEnableResponse,
        PacketType.AEN_ENABLE_RESPONSE,
        "AEN Enable",
        "aen-enable-response",
    ),
    _simple_response_descriptor(
        SetLinkResponse,
        PacketType.SET_LINK_RESPONSE,
        "Set Link",
        "set-link-response",
    ),
    _simple_response_descriptor(
        SetVlanFilterResponse,
        PacketType.SET_VLAN_FILTER_RESPONSE,
        "Set VLAN Filter",
        "set-vlan-filter-response",
    ),
    _simple_response_descriptor(
        EnableVlanResponse,
        PacketType.ENABLE_VLAN_RESPONSE,
        "Enable VLAN",
        "enable-vlan-response",
    ),
    _simple_response_descriptor(
        DisableVlanResponse,
        PacketType.DISABLE_VLAN_RESPONSE,
        "Disable VLAN",
        "disable-vlan-response",
    ),
    _simple_response_descriptor(
        SetMacAddressResponse,
        PacketType.SET_MAC_ADDRESS_RESPONSE,
        "Set MAC Address",
        "set-mac-address-response",
    ),
    _simple_response_descriptor(
        EnableBroadcastFilteringResponse,
        PacketType.ENABLE_BROADCAST_FILTERING_RESPONSE,
        "Enable Broadcast Filtering",
        "enable-broadcast-filtering-response",
    ),
    _simple_response_descriptor(
        DisableBroadcastFilteringResponse,
        PacketType.DISABLE_BROADCAST_FILTERING_RESPONSE,
        "Disable Broadcast Filtering",
        "disable-broadcast-filtering-response",
    ),
    _simple_response_descriptor(
        EnableGlobalMulticastFilteringResponse,
        PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE,
        "Enable Global Multicast Filtering",
        "enable-global-multicast-filtering-response",
    ),
    _simple_response_descriptor(
        DisableGlobalMulticastFilteringResponse,
        PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_RESPONSE,
        "Disable Global Multicast Filtering",
        "disable-global-multicast-filtering-response",
    ),
    _simple_response_descriptor(
        SetNcsiFlowControlResponse,
        PacketType.SET_NCSI_FLOW_CONTROL_RESPONSE,
        "Set NC-SI Flow Control",
        "set-ncsi-flow-control-response",
    ),
)

_DESCRIPTORS = (
    CLEAR_INITIAL_STATE_COMMAND_DESCRIPTOR,
    DESELECT_PACKAGE_COMMAND_DESCRIPTOR,
    ENABLE_CHANNEL_COMMAND_DESCRIPTOR,
    GET_VERSION_ID_COMMAND_DESCRIPTOR,
    GET_VERSION_ID_RESPONSE_DESCRIPTOR,
    *SIMPLE_RESPONSE_DESCRIPTORS,
)
_DESCRIPTORS_BY_MODEL = {descriptor.model: descriptor for descriptor in _DESCRIPTORS}
_DESCRIPTORS_BY_PACKET_TYPE = {int(descriptor.packet_type): descriptor for descriptor in _DESCRIPTORS}
