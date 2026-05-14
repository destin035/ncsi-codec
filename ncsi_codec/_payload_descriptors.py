from dataclasses import dataclass
from struct import pack, unpack
from typing import Callable, Optional, Tuple

from .errors import EncodeError, ValidationError
from .models import (
    AenEnableCommand,
    AenEnableResponse,
    AenModeFlags,
    AenType,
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
    PacketType,
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestCommand,
    QueryPendingNcPldmRequestResponse,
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
    SetVlanFilterCommand,
    SetVlanFilterResponse,
)


@dataclass(frozen=True)
class BodyField:
    name: str
    width: int
    reserved: bool = False
    label: Optional[str] = None
    repeated: bool = False


@dataclass(frozen=True)
class EncodeParameter:
    option: str
    dest: str
    value_type: str = "int"
    wrapper: Callable = None
    repeated: bool = False


@dataclass(frozen=True)
class PayloadField:
    name: str
    width: int
    presentation: str = "decimal"
    label: Optional[str] = None
    value_type: str = "int"
    repeated: bool = False
    count_name: Optional[str] = None
    reserved_after_count: int = 0
    option_name: Optional[str] = None

    @property
    def option(self):
        if self.option_name is not None:
            return self.option_name
        return "--" + self.name.replace("_", "-")

    @property
    def human_label(self):
        if self.label is not None:
            return self.label
        return self.name.replace("_", " ").title()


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
    allow_empty_opaque_body: bool = False
    aen_type: Optional[int] = None
    payload_fields: Tuple[PayloadField, ...] = ()

    @property
    def body_length(self):
        return sum(field.width for field in self.body_fields if not field.repeated)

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
        if self.kind == "asynchronous_event_notification":
            return "Asynchronous Event Notification: %s" % self.name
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


def descriptor_for_aen_type_or_none(aen_type):
    return _AEN_DESCRIPTORS_BY_AEN_TYPE.get(int(aen_type))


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


def _encode_reserved_u32_command_body(_descriptor, _payload):
    return b"\x00\x00\x00\x00"


def _decode_reserved_u32_command_body(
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
        raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[: descriptor.body_length] != b"\x00\x00\x00\x00":
        if strict:
            raise ValidationError("%s Control Command payload must be 4 reserved zero bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    return descriptor.model(package_id, channel_id, instance_id)


def _encode_aen_enable_command_body(_descriptor, payload):
    return b"\x00\x00\x00" + bytes([_validate_byte("mc_id", payload.mc_id)]) + pack("!I", payload.mode.raw)


def _decode_aen_enable_command_body(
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
        raise ValidationError("AEN Enable Control Command payload must be 8 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("AEN Enable Control Command payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[:3] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("AEN Enable Control Command reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    return AenEnableCommand(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        mc_id=body[3],
        mode=AenModeFlags(unpack("!I", body[4:8])[0]),
    )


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


def _encode_set_link_command_body(_descriptor, payload):
    return pack("!II", payload.link_mode, payload.oem_link_mode)


def _decode_set_link_command_body(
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
        raise ValidationError("Set Link Control Command payload must be 8 bytes")
    link_mode, oem_link_mode = unpack("!II", body)
    return descriptor.model(package_id, channel_id, instance_id, link_mode, oem_link_mode)


def _encode_get_link_status_response_body(_descriptor, payload):
    return pack(
        "!HHIII",
        payload.response_result.code,
        payload.response_result.reason,
        payload.link_status.raw,
        payload.other_indications,
        payload.oem_link_status,
    )


def _encode_get_capabilities_response_body(_descriptor, payload):
    return pack(
        "!HHIIIIIBBBB2xBB",
        payload.response_result.code,
        payload.response_result.reason,
        payload.capabilities,
        payload.broadcast_filter_capabilities,
        payload.multicast_filter_capabilities,
        payload.buffering_capabilities,
        payload.aen_control_support,
        payload.vlan_filter_count,
        payload.mixed_filter_count,
        payload.multicast_filter_count,
        payload.unicast_filter_count,
        payload.vlan_mode,
        payload.channel_count,
    )


def _decode_get_capabilities_response_body(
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
        raise ValidationError("Get Capabilities Control Response payload must be 32 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Get Capabilities Control Response payload must be 32 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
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
    ) = unpack("!HHIIIIIBBBB2xBB", body[: descriptor.body_length])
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


def _encode_payload_field_response_body(descriptor, payload):
    response_result = getattr(payload, "response_result", ResponseResult(0, 0))
    body = pack("!HH", response_result.code, response_result.reason)
    for field in descriptor.payload_fields:
        value = getattr(payload, field.name)
        if field.repeated:
            body += _encode_payload_field_count(field, value)
            for item in value:
                body += _encode_payload_field_value(field, item)
        else:
            body += _encode_payload_field_value(field, value)
    return body


def _encode_payload_field_count(field, values):
    count = len(values)
    _validate_uint(field.count_name or field.name + "_count", count, 1)
    return count.to_bytes(1, "big") + b"\x00" * field.reserved_after_count


def _encode_payload_field_value(field, value):
    if field.value_type == "mac":
        if len(value) != field.width:
            raise EncodeError("%s entries must be exactly %d bytes" % (field.name, field.width))
        return value
    _validate_uint(field.name, value, field.width)
    return value.to_bytes(field.width, "big")


def _decode_payload_field_response_body(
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
        raise ValidationError("%s Control Response payload must be %d bytes" % (descriptor.name, descriptor.body_length))
    has_repeated_fields = any(field.repeated for field in descriptor.payload_fields)
    if len(body) != descriptor.body_length and not has_repeated_fields:
        if strict:
            raise ValidationError("%s Control Response payload must be %d bytes" % (descriptor.name, descriptor.body_length))
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", body[:4])
    offset = 4
    kwargs = {
        "package_id": package_id,
        "channel_id": channel_id,
        "instance_id": instance_id,
        "response_result": ResponseResult(response_code, reason_code),
    }
    for field in descriptor.payload_fields:
        if field.repeated:
            count = body[offset]
            offset += 1
            if body[offset : offset + field.reserved_after_count] != b"\x00" * field.reserved_after_count:
                if strict:
                    raise ValidationError("%s Control Response reserved fields must be zero" % descriptor.name)
                if diagnostics is not None:
                    diagnostics.append("reserved response fields")
            offset += field.reserved_after_count
            expected_length = offset + count * field.width
            if len(body) != expected_length:
                if strict:
                    raise ValidationError("%s Control Response payload length does not match list counts" % descriptor.name)
                if diagnostics is not None:
                    diagnostics.append("list count fields do not match body length")
            list_bytes = body[offset:expected_length]
            kwargs[field.name] = tuple(
                _decode_payload_field_value(field, list_bytes[index : index + field.width])
                for index in range(0, len(list_bytes), field.width)
                if len(list_bytes[index : index + field.width]) == field.width
            )
            offset = expected_length
        else:
            kwargs[field.name] = _decode_payload_field_value(field, body[offset : offset + field.width])
            offset += field.width
    return descriptor.model(**kwargs)


def _decode_payload_field_value(field, value):
    if field.value_type == "mac":
        return value
    return int.from_bytes(value, "big")


def _encode_get_package_uuid_response_body(_descriptor, payload):
    if len(payload.uuid) != 16:
        raise EncodeError("uuid must be exactly 16 bytes")
    return pack("!HH", payload.response_result.code, payload.response_result.reason) + payload.uuid


def _decode_get_package_uuid_response_body(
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
        raise ValidationError("Get Package UUID Control Response payload must be 20 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Get Package UUID Control Response payload must be 20 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", body[:4])
    return GetPackageUuidResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        uuid=body[4:20],
    )


def _encode_link_status_change_aen_body(descriptor, payload):
    return b"\x00\x00\x00" + bytes([descriptor.aen_type]) + pack(
        "!II",
        payload.link_status.raw,
        payload.oem_link_status,
    )


def _encode_empty_aen_body(descriptor, _payload):
    return b"\x00\x00\x00" + bytes([descriptor.aen_type])


def _encode_host_driver_status_change_aen_body(descriptor, payload):
    return b"\x00\x00\x00" + bytes([descriptor.aen_type]) + pack(
        "!I",
        payload.host_driver_status.raw,
    )


def _encode_statistics_response_body(descriptor, payload):
    counters = tuple(field for field in descriptor.body_fields[2:] if not field.reserved)
    format_suffix = "".join(_integer_format_for_width(field.width) for field in counters)
    values = [getattr(payload, field.name) for field in counters]
    return pack(
        "!HH" + format_suffix,
        payload.response_result.code,
        payload.response_result.reason,
        *values,
    )


def _decode_statistics_response_body(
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
        raise ValidationError(
            "%s Control Response payload must be %d bytes" % (descriptor.name, descriptor.body_length)
        )
    counters = tuple(field for field in descriptor.body_fields[2:] if not field.reserved)
    unpacked = unpack("!HH" + "".join(_integer_format_for_width(field.width) for field in counters), body)
    response_code, reason_code = unpacked[:2]
    counter_values = {field.name: value for field, value in zip(counters, unpacked[2:])}
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        **counter_values,
    )


def _encode_get_parameters_response_body(_descriptor, payload):
    for mac_address in payload.mac_addresses:
        if len(mac_address) != 6:
            raise EncodeError("MAC address entries must be exactly 6 bytes")
    return pack(
        "!HHB2xBBxHIIIBB2xI",
        payload.response_result.code,
        payload.response_result.reason,
        payload.mac_address_count,
        payload.mac_address_enable_flags,
        payload.vlan_tag_count,
        payload.vlan_tag_enable_flags,
        payload.link_mode,
        payload.broadcast_filter_mode,
        payload.valid_modes,
        payload.vlan_mode,
        payload.flow_control_mode,
        payload.aen_control_mode,
    ) + b"".join(payload.mac_addresses) + pack("!" + "H" * len(payload.vlan_tags), *payload.vlan_tags)


def _decode_get_parameters_response_body(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    fixed_length = descriptor.body_length
    if len(body) < fixed_length:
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
    ) = unpack("!HHB2xBBxHIIIBB2xI", body[:fixed_length])
    list_bytes = body[fixed_length:]
    mac_address_bytes_length = mac_address_count * 6
    vlan_tag_bytes_length = vlan_tag_count * 2
    expected_length = fixed_length + mac_address_bytes_length + vlan_tag_bytes_length
    if len(body) != expected_length:
        if strict:
            raise ValidationError("Get Parameters Control Response payload length does not match list counts")
        if diagnostics is not None:
            diagnostics.append("list count fields do not match body length")

    observed_mac_address_bytes = list_bytes[:mac_address_bytes_length]
    observed_vlan_tag_bytes = list_bytes[mac_address_bytes_length:expected_length - fixed_length]
    mac_addresses = tuple(
        observed_mac_address_bytes[index : index + 6]
        for index in range(0, len(observed_mac_address_bytes), 6)
        if len(observed_mac_address_bytes[index : index + 6]) == 6
    )
    vlan_tags = tuple(
        unpack("!H", observed_vlan_tag_bytes[index : index + 2])[0]
        for index in range(0, len(observed_vlan_tag_bytes), 2)
        if len(observed_vlan_tag_bytes[index : index + 2]) == 2
    )
    return GetParametersResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        mac_address_enable_flags=mac_address_enable_flags,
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


def _encode_get_mc_mac_address_response_body(_descriptor, payload):
    for mac_address in payload.mac_addresses:
        if len(mac_address) != 6:
            raise EncodeError("MAC address entries must be exactly 6 bytes")
    return pack(
        "!HHB3x",
        payload.response_result.code,
        payload.response_result.reason,
        payload.address_count,
    ) + b"".join(payload.mac_addresses)


def _decode_get_mc_mac_address_response_body(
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
        raise ValidationError("Get MC MAC Address Control Response payload must be at least 8 bytes")
    response_code, reason_code, address_count = unpack("!HHB", body[:5])
    if body[5:8] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("Get MC MAC Address Control Response reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved response fields")
    expected_length = descriptor.body_length + address_count * 6
    if len(body) != expected_length:
        if strict:
            raise ValidationError("Get MC MAC Address Control Response payload length does not match address count")
        if diagnostics is not None:
            diagnostics.append("list count fields do not match body length")
    mac_address_bytes = body[descriptor.body_length:expected_length]
    mac_addresses = tuple(
        mac_address_bytes[index : index + 6]
        for index in range(0, len(mac_address_bytes), 6)
        if len(mac_address_bytes[index : index + 6]) == 6
    )
    return GetMcMacAddressResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        mac_addresses=mac_addresses,
    )


def _integer_format_for_width(width):
    if width == 4:
        return "I"
    if width == 8:
        return "Q"
    raise AssertionError("unsupported statistics counter width")


def _validate_byte(name, value):
    if not 0 <= value <= 0xFF:
        raise EncodeError("%s must be in range 0..255" % name)
    return value


def _validate_uint(name, value, width):
    if not 0 <= value < (1 << (width * 8)):
        raise EncodeError("%s must fit in %d bytes" % (name, width))
    return value


def _encode_set_vlan_filter_command_body(_descriptor, payload):
    return pack(
        "!HHHBB",
        0,
        payload.vlan_id,
        0,
        _validate_byte("filter_index", payload.filter_index),
        _validate_byte("enable", payload.enable),
    )


def _encode_reserved_three_byte_command_body(_descriptor, payload):
    value_field = _single_value_body_field(_descriptor)
    return b"\x00\x00\x00" + bytes([_validate_byte(value_field.name, getattr(payload, value_field.name))])


def _decode_reserved_three_byte_command_body(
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
        raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[:3] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("%s Control Command reserved fields must be zero" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    value_field = _single_value_body_field(descriptor)
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        **{value_field.name: body[3]},
    )


def _encode_u32_command_body(_descriptor, payload):
    value_field = _single_value_body_field(_descriptor)
    return pack("!I", getattr(payload, value_field.name))


def _decode_u32_command_body(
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
        raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("%s Control Command payload must be 4 bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    (value,) = unpack("!I", body[: descriptor.body_length])
    value_field = _single_value_body_field(descriptor)
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        **{value_field.name: value},
    )


def _single_value_body_field(descriptor):
    return tuple(field for field in descriptor.body_fields if not field.reserved and not field.repeated)[-1]


def _encode_set_mac_address_command_body(_descriptor, payload):
    if len(payload.mac_address) != 6:
        raise EncodeError("mac_address must be exactly 6 bytes")
    return payload.mac_address + bytes(
        [
            _validate_byte("mac_address_index", payload.mac_address_index),
            _validate_byte("address_type_and_operation", payload.address_type_and_operation),
        ]
    )


def _decode_set_mac_address_command_body(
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
        raise ValidationError("Set MAC Address Control Command payload must be 8 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Set MAC Address Control Command payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        mac_address=body[:6],
        mac_address_index=body[6],
        address_type_and_operation=body[7],
    )


def _encode_opaque_standard_body(_descriptor, payload):
    _validate_opaque_standard_body(_descriptor.name, payload.opaque_body, allow_empty=False)
    return payload.opaque_body


def _encode_oem_control_command_body(_descriptor, payload):
    return payload.iana_enterprise_number.value.to_bytes(4, "big") + payload.raw_body


def _encode_oem_control_response_body(_descriptor, payload):
    return (
        pack("!HH", payload.response_result.code, payload.response_result.reason)
        + payload.iana_enterprise_number.value.to_bytes(4, "big")
        + payload.raw_body
    )


def _decode_oem_control_command_body(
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
        raise ValidationError("OEM Control Command payload must include OEM Envelope")
    if body[0] != 0:
        if strict:
            raise ValidationError("OEM Control Command reserved envelope field must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved OEM envelope fields")
    return OemControlCommand(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        iana_enterprise_number=IanaEnterpriseNumber(int.from_bytes(body[1:4], "big")),
        raw_body=body[4:],
    )


def _decode_oem_control_response_body(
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
        raise ValidationError("OEM Control Response payload must include Response Result and OEM Envelope")
    response_code, reason_code = unpack("!HH", body[:4])
    if body[4] != 0:
        if strict:
            raise ValidationError("OEM Control Response reserved envelope field must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved OEM envelope fields")
    return OemControlResponse(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        iana_enterprise_number=IanaEnterpriseNumber(int.from_bytes(body[5:8], "big")),
        raw_body=body[8:],
    )


def _encode_opaque_standard_body_response(_descriptor, payload):
    _validate_opaque_standard_body(
        _descriptor.name,
        payload.opaque_body,
        allow_empty=_descriptor.allow_empty_opaque_body,
    )
    return pack("!HH", payload.response_result.code, payload.response_result.reason) + payload.opaque_body


def _decode_opaque_standard_body_command(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    _validate_opaque_standard_body(descriptor.name, body, allow_empty=False)
    return descriptor.model(package_id, channel_id, instance_id, body)


def _decode_opaque_standard_body_response(
    descriptor,
    package_id,
    channel_id,
    instance_id,
    body,
    *,
    strict=True,
    diagnostics=None,
):
    if len(body) < 4:
        raise ValidationError("%s Control Response payload must include Response Result" % descriptor.name)
    response_code, reason_code = unpack("!HH", body[:4])
    opaque_body = body[4:]
    _validate_opaque_standard_body(descriptor.name, opaque_body, allow_empty=descriptor.allow_empty_opaque_body)
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        opaque_body=opaque_body,
    )


def _encode_send_nc_pldm_reply_response_body(_descriptor, payload):
    pending_request = _validate_byte("pending_request", payload.pending_request)
    if pending_request not in (0, 1):
        raise EncodeError("pending_request must be 0 or 1")
    return pack(
        "!HH3xB",
        payload.response_result.code,
        payload.response_result.reason,
        pending_request,
    )


def _decode_send_nc_pldm_reply_response_body(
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
        raise ValidationError("Send NC PLDM Reply Control Response payload must be 8 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Send NC PLDM Reply Control Response payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code = unpack("!HH", body[:4])
    if body[4:7] != b"\x00\x00\x00":
        if strict:
            raise ValidationError("Send NC PLDM Reply Control Response reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved response fields")
    pending_request = body[7] & 0x01
    if body[7] & 0xFE:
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


def _validate_opaque_standard_body(name, body, *, allow_empty):
    if not body and allow_empty:
        return
    if len(body) < 4:
        raise ValidationError("%s opaque standard body must include PLDM Message Common Fields" % name)


def _decode_set_vlan_filter_command_body(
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
        raise ValidationError("Set VLAN Filter Control Command payload must be 8 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Set VLAN Filter Control Command payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    reserved, vlan_id, reserved1, filter_index, enable = unpack("!HHHBB", body[: descriptor.body_length])
    if reserved != 0 or reserved1 != 0:
        if strict:
            raise ValidationError("Set VLAN Filter Control Command reserved fields must be zero")
        if diagnostics is not None:
            diagnostics.append("reserved command fields")
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        vlan_id=vlan_id,
        filter_index=filter_index,
        enable=enable,
    )


def _decode_get_link_status_response_body(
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
        raise ValidationError("Get Link Status Control Response payload must be 16 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Get Link Status Control Response payload must be 16 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code, reason_code, link_status, other_indications, oem_link_status = unpack(
        "!HHIII", body[: descriptor.body_length]
    )
    return descriptor.model(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        response_result=ResponseResult(response_code, reason_code),
        link_status=LinkStatusFlags(link_status),
        other_indications=other_indications,
        oem_link_status=oem_link_status,
    )


def _decode_link_status_change_aen_body(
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
        raise ValidationError("Link Status Change AEN payload must be 12 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Link Status Change AEN payload must be 12 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[:3] != b"\x00\x00\x00" or body[3] != descriptor.aen_type:
        if strict:
            raise ValidationError("Link Status Change AEN reserved fields and type must match")
        if diagnostics is not None:
            diagnostics.append("reserved AEN fields")
    link_status, oem_link_status = unpack("!II", body[4: descriptor.body_length])
    return LinkStatusChangeAen(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        link_status=LinkStatusFlags(link_status),
        oem_link_status=oem_link_status,
    )


def _decode_empty_aen_body(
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
        raise ValidationError("%s AEN payload must be 4 bytes" % descriptor.name)
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("%s AEN payload must be 4 bytes" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[:3] != b"\x00\x00\x00" or body[3] != descriptor.aen_type:
        if strict:
            raise ValidationError("%s AEN reserved fields and type must match" % descriptor.name)
        if diagnostics is not None:
            diagnostics.append("reserved AEN fields")
    return descriptor.model(package_id, channel_id, instance_id)


def _decode_host_driver_status_change_aen_body(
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
        raise ValidationError("Host Network Controller Driver Status Change AEN payload must be 8 bytes")
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError("Host Network Controller Driver Status Change AEN payload must be 8 bytes")
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    if body[:3] != b"\x00\x00\x00" or body[3] != descriptor.aen_type:
        if strict:
            raise ValidationError("Host Network Controller Driver Status Change AEN reserved fields and type must match")
        if diagnostics is not None:
            diagnostics.append("reserved AEN fields")
    (host_driver_status,) = unpack("!I", body[4: descriptor.body_length])
    return HostNetworkControllerDriverStatusChangeAen(
        package_id=package_id,
        channel_id=channel_id,
        instance_id=instance_id,
        host_driver_status=HostDriverStatusFlags(host_driver_status),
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


def _set_link_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update({"link_mode": payload.link_mode, "oem_link_mode": payload.oem_link_mode})
    return result


def _set_link_command_human_body_lines(_descriptor, payload):
    return [
        "Link Mode: 0x%08x" % payload.link_mode,
        "OEM Link Mode: 0x%08x" % payload.oem_link_mode,
    ]


def _bitfield_to_json(value):
    return {
        "raw": value.raw,
        "known_flags": list(value.known_flags),
        "unknown_mask": value.unknown_mask,
    }


def _format_flags(flags):
    if flags:
        return ", ".join(flags)
    return "none"


def _get_link_status_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "link_status": _bitfield_to_json(payload.link_status),
            "other_indications": payload.other_indications,
            "oem_link_status": payload.oem_link_status,
        }
    )
    return result


def _get_link_status_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Link Status: 0x%08x" % payload.link_status.raw,
        "Known Link Status Flags: %s" % _format_flags(payload.link_status.known_flags),
        "Unknown Link Status Mask: 0x%08x" % payload.link_status.unknown_mask,
        "Other Indications: 0x%08x" % payload.other_indications,
        "OEM Link Status: 0x%08x" % payload.oem_link_status,
    ]


def _aen_enable_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update({"mc_id": payload.mc_id, "mode": _bitfield_to_json(payload.mode)})
    return result


def _aen_enable_command_human_body_lines(_descriptor, payload):
    return [
        "MC ID: %d" % payload.mc_id,
        "AEN Mode: 0x%08x" % payload.mode.raw,
        "Known AEN Mode Flags: %s" % _format_flags(payload.mode.known_flags),
        "Unknown AEN Mode Mask: 0x%08x" % payload.mode.unknown_mask,
    ]


def _get_capabilities_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "capabilities": payload.capabilities,
            "broadcast_filter_capabilities": payload.broadcast_filter_capabilities,
            "multicast_filter_capabilities": payload.multicast_filter_capabilities,
            "buffering_capabilities": payload.buffering_capabilities,
            "aen_control_support": payload.aen_control_support,
            "vlan_filter_count": payload.vlan_filter_count,
            "mixed_filter_count": payload.mixed_filter_count,
            "multicast_filter_count": payload.multicast_filter_count,
            "unicast_filter_count": payload.unicast_filter_count,
            "vlan_mode": payload.vlan_mode,
            "channel_count": payload.channel_count,
        }
    )
    return result


def _get_capabilities_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Capabilities: 0x%08x" % payload.capabilities,
        "Broadcast Filter Capabilities: 0x%08x" % payload.broadcast_filter_capabilities,
        "Multicast Filter Capabilities: 0x%08x" % payload.multicast_filter_capabilities,
        "AEN Control Support: 0x%08x" % payload.aen_control_support,
        "Channel Count: %d" % payload.channel_count,
    ]


def _payload_field_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    for field in descriptor.payload_fields:
        value = getattr(payload, field.name)
        if field.repeated and field.presentation == "bytes_hex":
            result[field.name + "_hex"] = [item.hex() for item in value]
        elif field.presentation == "bytes_hex":
            result[field.name + "_hex"] = value.hex()
        else:
            result[field.name] = value
    return result


def _payload_field_response_human_body_lines(descriptor, payload):
    lines = [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
    ]
    for field in descriptor.payload_fields:
        value = getattr(payload, field.name)
        if field.repeated and field.presentation == "bytes_hex":
            lines.append("%s: %s" % (field.human_label, _format_hex_list(value)))
        elif field.presentation == "hex":
            lines.append("%s: 0x%s" % (field.human_label, value.to_bytes(field.width, "big").hex()))
        elif field.presentation == "bytes_hex":
            lines.append("%s: %s" % (field.human_label, value.hex()))
        else:
            lines.append("%s: %d" % (field.human_label, value))
    return lines


def _get_package_uuid_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result["uuid_hex"] = payload.uuid.hex()
    return result


def _get_package_uuid_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "UUID: %s" % payload.uuid.hex(),
    ]


def _link_status_change_aen_to_json(descriptor, payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "aen_type": descriptor.aen_type,
        "link_status": _bitfield_to_json(payload.link_status),
        "oem_link_status": payload.oem_link_status,
    }


def _link_status_change_aen_human_body_lines(descriptor, payload):
    return [
        "AEN Type: %d" % descriptor.aen_type,
        "Link Status: 0x%08x" % payload.link_status.raw,
        "Known Link Status Flags: %s" % _format_flags(payload.link_status.known_flags),
        "Unknown Link Status Mask: 0x%08x" % payload.link_status.unknown_mask,
        "OEM Link Status: 0x%08x" % payload.oem_link_status,
    ]


def _empty_aen_to_json(descriptor, _payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "aen_type": descriptor.aen_type,
    }


def _empty_aen_human_body_lines(descriptor, _payload):
    return ["AEN Type: %d" % descriptor.aen_type]


def _host_driver_status_change_aen_to_json(descriptor, payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "aen_type": descriptor.aen_type,
        "host_driver_status": _bitfield_to_json(payload.host_driver_status),
    }


def _host_driver_status_change_aen_human_body_lines(descriptor, payload):
    return [
        "AEN Type: %d" % descriptor.aen_type,
        "Host Driver Status: 0x%08x" % payload.host_driver_status.raw,
        "Known Host Driver Status Flags: %s" % _format_flags(payload.host_driver_status.known_flags),
        "Unknown Host Driver Status Mask: 0x%08x" % payload.host_driver_status.unknown_mask,
    ]


def _statistics_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    for field in descriptor.body_fields[2:]:
        if not field.reserved:
            result[field.name] = getattr(payload, field.name)
    return result


def _statistics_response_human_body_lines(descriptor, payload):
    lines = [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
    ]
    for field in descriptor.body_fields[2:]:
        if not field.reserved:
            lines.append("%s: %d" % (field.label, getattr(payload, field.name)))
    return lines


def _get_parameters_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "mac_address_count": payload.mac_address_count,
            "mac_address_enable_flags": payload.mac_address_enable_flags,
            "vlan_tag_count": payload.vlan_tag_count,
            "vlan_tag_enable_flags": payload.vlan_tag_enable_flags,
            "link_mode": payload.link_mode,
            "broadcast_filter_mode": payload.broadcast_filter_mode,
            "valid_modes": payload.valid_modes,
            "vlan_mode": payload.vlan_mode,
            "flow_control_mode": payload.flow_control_mode,
            "aen_control_mode": payload.aen_control_mode,
            "mac_addresses_hex": [mac_address.hex() for mac_address in payload.mac_addresses],
            "vlan_tags": list(payload.vlan_tags),
        }
    )
    return result


def _format_hex_list(values):
    if values:
        return ", ".join(value.hex() for value in values)
    return "none"


def _format_vlan_tags(values):
    if values:
        return ", ".join("0x%04x" % value for value in values)
    return "none"


def _get_parameters_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "MAC Address Count: %d" % payload.mac_address_count,
        "MAC Address Enable Flags: 0x%02x" % payload.mac_address_enable_flags,
        "VLAN Tag Count: %d" % payload.vlan_tag_count,
        "VLAN Tag Enable Flags: 0x%04x" % payload.vlan_tag_enable_flags,
        "Link Mode: 0x%08x" % payload.link_mode,
        "Broadcast Filter Mode: 0x%08x" % payload.broadcast_filter_mode,
        "Valid Modes: 0x%08x" % payload.valid_modes,
        "VLAN Mode: %d" % payload.vlan_mode,
        "Flow Control Mode: %d" % payload.flow_control_mode,
        "AEN Control Mode: 0x%08x" % payload.aen_control_mode,
        "MAC Addresses: %s" % _format_hex_list(payload.mac_addresses),
        "VLAN Tags: %s" % _format_vlan_tags(payload.vlan_tags),
    ]


def _get_mc_mac_address_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "address_count": payload.address_count,
            "mac_addresses_hex": [mac_address.hex() for mac_address in payload.mac_addresses],
        }
    )
    return result


def _get_mc_mac_address_response_human_body_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Address Count: %d" % payload.address_count,
        "MAC Addresses: %s" % _format_hex_list(payload.mac_addresses),
    ]


def _set_vlan_filter_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update(
        {
            "vlan_id": payload.vlan_id,
            "filter_index": payload.filter_index,
            "enable": payload.enable,
        }
    )
    return result


def _set_vlan_filter_command_human_body_lines(_descriptor, payload):
    return [
        "VLAN ID: 0x%04x" % payload.vlan_id,
        "Filter Index: %d" % payload.filter_index,
        "Enable: %d" % payload.enable,
    ]


def _single_mode_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    value_field = _single_value_body_field(descriptor)
    result[value_field.name] = getattr(payload, value_field.name)
    return result


def _enable_vlan_command_human_body_lines(_descriptor, payload):
    return ["VLAN Mode: %d" % payload.mode]


def _flow_control_command_human_body_lines(_descriptor, payload):
    return ["Flow Control Mode: %d" % payload.mode]


def _mode_command_human_body_lines(label):
    def _human_body_lines(_descriptor, payload):
        value_field = _single_value_body_field(_descriptor)
        return ["%s: 0x%08x" % (label, getattr(payload, value_field.name))]

    return _human_body_lines


def _set_mac_address_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update(
        {
            "mac_address_hex": payload.mac_address.hex(),
            "mac_address_index": payload.mac_address_index,
            "address_type_and_operation": payload.address_type_and_operation,
        }
    )
    return result


def _set_mac_address_command_human_body_lines(_descriptor, payload):
    return [
        "MAC Address: %s" % payload.mac_address.hex(),
        "MAC Address Index: %d" % payload.mac_address_index,
        "Address Type And Operation: 0x%02x" % payload.address_type_and_operation,
    ]


def _opaque_standard_body_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update(
        {
            "body_kind": "opaque_standard_body",
            "opaque_body_hex": payload.opaque_body.hex(),
        }
    )
    return result


def _iana_enterprise_number_to_json(value):
    return {"value": value.value, "hex": "0x%06x" % value.value}


def _oem_control_command_to_json(descriptor, payload):
    result = _command_to_json(descriptor, payload)
    result.update(
        {
            "body_kind": "oem_envelope",
            "iana_enterprise_number": _iana_enterprise_number_to_json(payload.iana_enterprise_number),
            "raw_body_hex": payload.raw_body.hex(),
        }
    )
    return result


def _oem_control_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "body_kind": "oem_envelope",
            "iana_enterprise_number": _iana_enterprise_number_to_json(payload.iana_enterprise_number),
            "raw_body_hex": payload.raw_body.hex(),
        }
    )
    return result


def _oem_control_command_human_lines(_descriptor, payload):
    return [
        "IANA Enterprise Number: %d (0x%06x)" % (
            payload.iana_enterprise_number.value,
            payload.iana_enterprise_number.value,
        ),
        "Raw Body: %s" % payload.raw_body.hex(),
    ]


def _oem_control_response_human_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "IANA Enterprise Number: %d (0x%06x)" % (
            payload.iana_enterprise_number.value,
            payload.iana_enterprise_number.value,
        ),
        "Raw Body: %s" % payload.raw_body.hex(),
    ]


def _opaque_standard_body_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result.update(
        {
            "body_kind": "opaque_standard_body",
            "opaque_body_hex": payload.opaque_body.hex(),
        }
    )
    return result


def _opaque_standard_body_human_lines(_descriptor, payload):
    return ["Opaque Standard Body: %s" % payload.opaque_body.hex()]


def _opaque_standard_body_response_human_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Opaque Standard Body: %s" % payload.opaque_body.hex(),
    ]


def _send_nc_pldm_reply_response_to_json(descriptor, payload):
    result = _simple_response_to_json(descriptor, payload)
    result["pending_request"] = payload.pending_request
    return result


def _send_nc_pldm_reply_response_human_lines(_descriptor, payload):
    return [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
        "Pending Request: %d" % payload.pending_request,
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


def _reserved_u32_command_descriptor(model, packet_type, name, cli_name):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_command",
        name=name,
        cli_name=cli_name,
        body_fields=(BodyField("reserved", 4, reserved=True),),
        encode_parameters=(),
        _encode_body=_encode_reserved_u32_command_body,
        _decode_body=_decode_reserved_u32_command_body,
        _to_json=_command_to_json,
        _human_body_lines=_empty_human_body_lines,
    )


def _opaque_standard_body_command_descriptor(model, packet_type, name, cli_name):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_command",
        name=name,
        cli_name=cli_name,
        body_fields=(BodyField("opaque_body", 1, repeated=True),),
        encode_parameters=(EncodeParameter("--opaque-body", "opaque_body", value_type="hex"),),
        _encode_body=_encode_opaque_standard_body,
        _decode_body=_decode_opaque_standard_body_command,
        _to_json=_opaque_standard_body_to_json,
        _human_body_lines=_opaque_standard_body_human_lines,
    )


def _opaque_standard_body_response_descriptor(model, packet_type, name, cli_name, *, allow_empty=False):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_response",
        name=name,
        cli_name=cli_name,
        body_fields=(
            BodyField("response_code", 2),
            BodyField("reason_code", 2),
            BodyField("opaque_body", 1, repeated=True),
        ),
        encode_parameters=(
            EncodeParameter("--response-code", "response_code"),
            EncodeParameter("--reason-code", "reason_code"),
            EncodeParameter("--opaque-body", "opaque_body", value_type="hex"),
        ),
        _encode_body=_encode_opaque_standard_body_response,
        _decode_body=_decode_opaque_standard_body_response,
        _to_json=_opaque_standard_body_response_to_json,
        _human_body_lines=_opaque_standard_body_response_human_lines,
        allow_empty_opaque_body=allow_empty,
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


def _reserved_three_byte_command_descriptor(
    model,
    packet_type,
    name,
    cli_name,
    human_body_lines,
    *,
    value_name="mode",
    option="--mode",
):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_command",
        name=name,
        cli_name=cli_name,
        body_fields=(
            BodyField("reserved", 3, reserved=True),
            BodyField(value_name, 1),
        ),
        encode_parameters=(EncodeParameter(option, value_name),),
        _encode_body=_encode_reserved_three_byte_command_body,
        _decode_body=_decode_reserved_three_byte_command_body,
        _to_json=_single_mode_command_to_json,
        _human_body_lines=human_body_lines,
    )


def _u32_command_descriptor(model, packet_type, name, cli_name, human_body_lines, *, value_name="mode", option="--mode"):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_command",
        name=name,
        cli_name=cli_name,
        body_fields=(BodyField(value_name, 4),),
        encode_parameters=(EncodeParameter(option, value_name),),
        _encode_body=_encode_u32_command_body,
        _decode_body=_decode_u32_command_body,
        _to_json=_single_mode_command_to_json,
        _human_body_lines=human_body_lines,
    )


def _statistics_response_descriptor(model, packet_type, name, cli_name, counters):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_response",
        name=name,
        cli_name=cli_name,
        body_fields=(
            BodyField("response_code", 2),
            BodyField("reason_code", 2),
            *tuple(BodyField(field, width, label=label) for field, width, label in counters),
        ),
        encode_parameters=(
            EncodeParameter("--response-code", "response_code"),
            EncodeParameter("--reason-code", "reason_code"),
            *tuple(EncodeParameter("--" + field.replace("_", "-"), field) for field, _width, _label in counters),
        ),
        _encode_body=_encode_statistics_response_body,
        _decode_body=_decode_statistics_response_body,
        _to_json=_statistics_response_to_json,
        _human_body_lines=_statistics_response_human_body_lines,
    )


def _payload_field_response_descriptor(model, packet_type, name, cli_name, payload_fields):
    return PayloadDescriptor(
        model=model,
        packet_type=packet_type,
        kind="control_response",
        name=name,
        cli_name=cli_name,
        body_fields=(
            BodyField("response_code", 2),
            BodyField("reason_code", 2),
            *tuple(
                body_field
                for field in payload_fields
                for body_field in _body_fields_for_payload_field(field)
            ),
        ),
        encode_parameters=tuple(
            EncodeParameter(field.option, field.name, value_type=field.value_type, repeated=field.repeated)
            for field in payload_fields
        ),
        _encode_body=_encode_payload_field_response_body,
        _decode_body=_decode_payload_field_response_body,
        _to_json=_payload_field_response_to_json,
        _human_body_lines=_payload_field_response_human_body_lines,
        payload_fields=tuple(payload_fields),
    )


def _body_fields_for_payload_field(field):
    if not field.repeated:
        return (BodyField(field.name, field.width, label=field.human_label),)
    fields = [BodyField(field.count_name or field.name + "_count", 1)]
    if field.reserved_after_count:
        fields.append(BodyField("reserved", field.reserved_after_count, reserved=True))
    fields.append(BodyField(field.name, field.width, label=field.human_label, repeated=True))
    return tuple(fields)


GET_PARAMETERS_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=GetParametersResponse,
    packet_type=PacketType.GET_PARAMETERS_RESPONSE,
    kind="control_response",
    name="Get Parameters",
    cli_name="get-parameters-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("mac_address_count", 1),
        BodyField("reserved", 2, reserved=True),
        BodyField("mac_address_enable_flags", 1),
        BodyField("vlan_tag_count", 1),
        BodyField("reserved", 1, reserved=True),
        BodyField("vlan_tag_enable_flags", 2),
        BodyField("link_mode", 4),
        BodyField("broadcast_filter_mode", 4),
        BodyField("valid_modes", 4),
        BodyField("vlan_mode", 1),
        BodyField("flow_control_mode", 1),
        BodyField("reserved", 2, reserved=True),
        BodyField("aen_control_mode", 4),
        BodyField("mac_addresses", 6, repeated=True),
        BodyField("vlan_tags", 2, repeated=True),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--mac-address-enable-flags", "mac_address_enable_flags"),
        EncodeParameter("--vlan-tag-enable-flags", "vlan_tag_enable_flags"),
        EncodeParameter("--link-mode", "link_mode"),
        EncodeParameter("--broadcast-filter-mode", "broadcast_filter_mode"),
        EncodeParameter("--valid-modes", "valid_modes"),
        EncodeParameter("--vlan-mode", "vlan_mode"),
        EncodeParameter("--flow-control-mode", "flow_control_mode"),
        EncodeParameter("--aen-control-mode", "aen_control_mode"),
        EncodeParameter("--mac-address", "mac_addresses", value_type="mac", repeated=True),
        EncodeParameter("--vlan-tag", "vlan_tags", repeated=True),
    ),
    _encode_body=_encode_get_parameters_response_body,
    _decode_body=_decode_get_parameters_response_body,
    _to_json=_get_parameters_response_to_json,
    _human_body_lines=_get_parameters_response_human_body_lines,
)


GET_MC_MAC_ADDRESS_RESPONSE_DESCRIPTOR = _payload_field_response_descriptor(
    GetMcMacAddressResponse,
    PacketType.GET_MC_MAC_ADDRESS_RESPONSE,
    "Get MC MAC Address",
    "get-mc-mac-address-response",
    (
        PayloadField(
            "mac_addresses",
            6,
            presentation="bytes_hex",
            label="MAC Addresses",
            value_type="mac",
            repeated=True,
            count_name="address_count",
            reserved_after_count=3,
            option_name="--mac-address",
        ),
    ),
)


GET_PACKAGE_STATUS_RESPONSE_DESCRIPTOR = _payload_field_response_descriptor(
    GetPackageStatusResponse,
    PacketType.GET_PACKAGE_STATUS_RESPONSE,
    "Get Package Status",
    "get-package-status-response",
    (
        PayloadField("hardware_arbitration_status", 4, presentation="hex", label="Hardware Arbitration Status"),
    ),
)


GET_PACKAGE_UUID_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=GetPackageUuidResponse,
    packet_type=PacketType.GET_PACKAGE_UUID_RESPONSE,
    kind="control_response",
    name="Get Package UUID",
    cli_name="get-package-uuid-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("uuid", 16),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--uuid", "uuid", value_type="hex"),
    ),
    _encode_body=_encode_get_package_uuid_response_body,
    _decode_body=_decode_get_package_uuid_response_body,
    _to_json=_get_package_uuid_response_to_json,
    _human_body_lines=_get_package_uuid_response_human_body_lines,
)


CLEAR_INITIAL_STATE_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    ClearInitialStateCommand,
    PacketType.CLEAR_INITIAL_STATE_COMMAND,
    "Clear Initial State",
    "clear-initial-state",
)


SELECT_PACKAGE_COMMAND_DESCRIPTOR = _reserved_three_byte_command_descriptor(
    SelectPackageCommand,
    PacketType.SELECT_PACKAGE_COMMAND,
    "Select Package",
    "select-package",
    _mode_command_human_body_lines("Hardware Arbitration"),
    value_name="hardware_arbitration",
    option="--hardware-arbitration",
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


DISABLE_CHANNEL_COMMAND_DESCRIPTOR = _reserved_three_byte_command_descriptor(
    DisableChannelCommand,
    PacketType.DISABLE_CHANNEL_COMMAND,
    "Disable Channel",
    "disable-channel",
    _mode_command_human_body_lines("Allow Link Down"),
    value_name="allow_link_down",
    option="--allow-link-down",
)


RESET_CHANNEL_COMMAND_DESCRIPTOR = _reserved_u32_command_descriptor(
    ResetChannelCommand,
    PacketType.RESET_CHANNEL_COMMAND,
    "Reset Channel",
    "reset-channel",
)


ENABLE_CHANNEL_NETWORK_TX_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    EnableChannelNetworkTxCommand,
    PacketType.ENABLE_CHANNEL_NETWORK_TX_COMMAND,
    "Enable Channel Network TX",
    "enable-channel-network-tx",
)


DISABLE_CHANNEL_NETWORK_TX_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    DisableChannelNetworkTxCommand,
    PacketType.DISABLE_CHANNEL_NETWORK_TX_COMMAND,
    "Disable Channel Network TX",
    "disable-channel-network-tx",
)


AEN_ENABLE_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=AenEnableCommand,
    packet_type=PacketType.AEN_ENABLE_COMMAND,
    kind="control_command",
    name="AEN Enable",
    cli_name="aen-enable",
    body_fields=(
        BodyField("reserved", 3, reserved=True),
        BodyField("mc_id", 1),
        BodyField("mode", 4),
    ),
    encode_parameters=(
        EncodeParameter("--mc-id", "mc_id"),
        EncodeParameter("--mode", "mode", wrapper=AenModeFlags),
    ),
    _encode_body=_encode_aen_enable_command_body,
    _decode_body=_decode_aen_enable_command_body,
    _to_json=_aen_enable_command_to_json,
    _human_body_lines=_aen_enable_command_human_body_lines,
)


GET_LINK_STATUS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetLinkStatusCommand,
    PacketType.GET_LINK_STATUS_COMMAND,
    "Get Link Status",
    "get-link-status",
)


GET_CAPABILITIES_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetCapabilitiesCommand,
    PacketType.GET_CAPABILITIES_COMMAND,
    "Get Capabilities",
    "get-capabilities",
)


GET_PARAMETERS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetParametersCommand,
    PacketType.GET_PARAMETERS_COMMAND,
    "Get Parameters",
    "get-parameters",
)


GET_CONTROLLER_PACKET_STATISTICS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetControllerPacketStatisticsCommand,
    PacketType.GET_CONTROLLER_PACKET_STATISTICS_COMMAND,
    "Get Controller Packet Statistics",
    "get-controller-packet-statistics",
)


GET_NCSI_STATISTICS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetNcsiStatisticsCommand,
    PacketType.GET_NCSI_STATISTICS_COMMAND,
    "Get NC-SI Statistics",
    "get-ncsi-statistics",
)


GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetNcsiPassThroughStatisticsCommand,
    PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND,
    "Get NC-SI Pass-through Statistics",
    "get-ncsi-pass-through-statistics",
)


GET_PACKAGE_STATUS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetPackageStatusCommand,
    PacketType.GET_PACKAGE_STATUS_COMMAND,
    "Get Package Status",
    "get-package-status",
)


GET_PACKAGE_UUID_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetPackageUuidCommand,
    PacketType.GET_PACKAGE_UUID_COMMAND,
    "Get Package UUID",
    "get-package-uuid",
)


QUERY_PENDING_NC_PLDM_REQUEST_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    QueryPendingNcPldmRequestCommand,
    PacketType.QUERY_PENDING_NC_PLDM_REQUEST_COMMAND,
    "Query Pending NC PLDM Request",
    "query-pending-nc-pldm-request",
)


GET_MC_MAC_ADDRESS_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    GetMcMacAddressCommand,
    PacketType.GET_MC_MAC_ADDRESS_COMMAND,
    "Get MC MAC Address",
    "get-mc-mac-address",
)


DISABLE_VLAN_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    DisableVlanCommand,
    PacketType.DISABLE_VLAN_COMMAND,
    "Disable VLAN",
    "disable-vlan",
)


DISABLE_BROADCAST_FILTERING_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    DisableBroadcastFilteringCommand,
    PacketType.DISABLE_BROADCAST_FILTERING_COMMAND,
    "Disable Broadcast Filtering",
    "disable-broadcast-filtering",
)


DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND_DESCRIPTOR = _empty_command_descriptor(
    DisableGlobalMulticastFilteringCommand,
    PacketType.DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND,
    "Disable Global Multicast Filtering",
    "disable-global-multicast-filtering",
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


SET_LINK_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=SetLinkCommand,
    packet_type=PacketType.SET_LINK_COMMAND,
    kind="control_command",
    name="Set Link",
    cli_name="set-link",
    body_fields=(
        BodyField("link_mode", 4),
        BodyField("oem_link_mode", 4),
    ),
    encode_parameters=(
        EncodeParameter("--link-mode", "link_mode"),
        EncodeParameter("--oem-link-mode", "oem_link_mode"),
    ),
    _encode_body=_encode_set_link_command_body,
    _decode_body=_decode_set_link_command_body,
    _to_json=_set_link_command_to_json,
    _human_body_lines=_set_link_command_human_body_lines,
)


GET_LINK_STATUS_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=GetLinkStatusResponse,
    packet_type=PacketType.GET_LINK_STATUS_RESPONSE,
    kind="control_response",
    name="Get Link Status",
    cli_name="get-link-status-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("link_status", 4),
        BodyField("other_indications", 4),
        BodyField("oem_link_status", 4),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--link-status", "link_status", wrapper=LinkStatusFlags),
        EncodeParameter("--other-indications", "other_indications"),
        EncodeParameter("--oem-link-status", "oem_link_status"),
    ),
    _encode_body=_encode_get_link_status_response_body,
    _decode_body=_decode_get_link_status_response_body,
    _to_json=_get_link_status_response_to_json,
    _human_body_lines=_get_link_status_response_human_body_lines,
)


GET_CAPABILITIES_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=GetCapabilitiesResponse,
    packet_type=PacketType.GET_CAPABILITIES_RESPONSE,
    kind="control_response",
    name="Get Capabilities",
    cli_name="get-capabilities-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("capabilities", 4),
        BodyField("broadcast_filter_capabilities", 4),
        BodyField("multicast_filter_capabilities", 4),
        BodyField("buffering_capabilities", 4),
        BodyField("aen_control_support", 4),
        BodyField("vlan_filter_count", 1),
        BodyField("mixed_filter_count", 1),
        BodyField("multicast_filter_count", 1),
        BodyField("unicast_filter_count", 1),
        BodyField("reserved", 2, reserved=True),
        BodyField("vlan_mode", 1),
        BodyField("channel_count", 1),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--capabilities", "capabilities"),
        EncodeParameter("--broadcast-filter-capabilities", "broadcast_filter_capabilities"),
        EncodeParameter("--multicast-filter-capabilities", "multicast_filter_capabilities"),
        EncodeParameter("--buffering-capabilities", "buffering_capabilities"),
        EncodeParameter("--aen-control-support", "aen_control_support"),
        EncodeParameter("--vlan-filter-count", "vlan_filter_count"),
        EncodeParameter("--mixed-filter-count", "mixed_filter_count"),
        EncodeParameter("--multicast-filter-count", "multicast_filter_count"),
        EncodeParameter("--unicast-filter-count", "unicast_filter_count"),
        EncodeParameter("--vlan-mode", "vlan_mode"),
        EncodeParameter("--channel-count", "channel_count"),
    ),
    _encode_body=_encode_get_capabilities_response_body,
    _decode_body=_decode_get_capabilities_response_body,
    _to_json=_get_capabilities_response_to_json,
    _human_body_lines=_get_capabilities_response_human_body_lines,
)


LINK_STATUS_CHANGE_AEN_DESCRIPTOR = PayloadDescriptor(
    model=LinkStatusChangeAen,
    packet_type=0xFF,
    kind="asynchronous_event_notification",
    name="Link Status Change",
    cli_name="link-status-change-aen",
    body_fields=(
        BodyField("reserved", 3, reserved=True),
        BodyField("aen_type", 1),
        BodyField("link_status", 4),
        BodyField("oem_link_status", 4),
    ),
    encode_parameters=(
        EncodeParameter("--link-status", "link_status", wrapper=LinkStatusFlags),
        EncodeParameter("--oem-link-status", "oem_link_status"),
    ),
    _encode_body=_encode_link_status_change_aen_body,
    _decode_body=_decode_link_status_change_aen_body,
    _to_json=_link_status_change_aen_to_json,
    _human_body_lines=_link_status_change_aen_human_body_lines,
    aen_type=AenType.LINK_STATUS_CHANGE,
)


CONFIGURATION_REQUIRED_AEN_DESCRIPTOR = PayloadDescriptor(
    model=ConfigurationRequiredAen,
    packet_type=0xFF,
    kind="asynchronous_event_notification",
    name="Configuration Required",
    cli_name="configuration-required-aen",
    body_fields=(
        BodyField("reserved", 3, reserved=True),
        BodyField("aen_type", 1),
    ),
    encode_parameters=(),
    _encode_body=_encode_empty_aen_body,
    _decode_body=_decode_empty_aen_body,
    _to_json=_empty_aen_to_json,
    _human_body_lines=_empty_aen_human_body_lines,
    aen_type=AenType.CONFIGURATION_REQUIRED,
)


HOST_DRIVER_STATUS_CHANGE_AEN_DESCRIPTOR = PayloadDescriptor(
    model=HostNetworkControllerDriverStatusChangeAen,
    packet_type=0xFF,
    kind="asynchronous_event_notification",
    name="Host Network Controller Driver Status Change",
    cli_name="host-driver-status-change-aen",
    body_fields=(
        BodyField("reserved", 3, reserved=True),
        BodyField("aen_type", 1),
        BodyField("host_driver_status", 4),
    ),
    encode_parameters=(EncodeParameter("--host-driver-status", "host_driver_status", wrapper=HostDriverStatusFlags),),
    _encode_body=_encode_host_driver_status_change_aen_body,
    _decode_body=_decode_host_driver_status_change_aen_body,
    _to_json=_host_driver_status_change_aen_to_json,
    _human_body_lines=_host_driver_status_change_aen_human_body_lines,
    aen_type=AenType.HOST_NETWORK_CONTROLLER_DRIVER_STATUS_CHANGE,
)


SET_VLAN_FILTER_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=SetVlanFilterCommand,
    packet_type=PacketType.SET_VLAN_FILTER_COMMAND,
    kind="control_command",
    name="Set VLAN Filter",
    cli_name="set-vlan-filter",
    body_fields=(
        BodyField("reserved", 2, reserved=True),
        BodyField("vlan_id", 2),
        BodyField("reserved", 2, reserved=True),
        BodyField("filter_index", 1),
        BodyField("enable", 1),
    ),
    encode_parameters=(
        EncodeParameter("--vlan-id", "vlan_id"),
        EncodeParameter("--filter-index", "filter_index"),
        EncodeParameter("--enable", "enable"),
    ),
    _encode_body=_encode_set_vlan_filter_command_body,
    _decode_body=_decode_set_vlan_filter_command_body,
    _to_json=_set_vlan_filter_command_to_json,
    _human_body_lines=_set_vlan_filter_command_human_body_lines,
)


ENABLE_VLAN_COMMAND_DESCRIPTOR = _reserved_three_byte_command_descriptor(
    EnableVlanCommand,
    PacketType.ENABLE_VLAN_COMMAND,
    "Enable VLAN",
    "enable-vlan",
    _enable_vlan_command_human_body_lines,
)


SET_NCSI_FLOW_CONTROL_COMMAND_DESCRIPTOR = _reserved_three_byte_command_descriptor(
    SetNcsiFlowControlCommand,
    PacketType.SET_NCSI_FLOW_CONTROL_COMMAND,
    "Set NC-SI Flow Control",
    "set-ncsi-flow-control",
    _flow_control_command_human_body_lines,
)


SET_MAC_ADDRESS_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=SetMacAddressCommand,
    packet_type=PacketType.SET_MAC_ADDRESS_COMMAND,
    kind="control_command",
    name="Set MAC Address",
    cli_name="set-mac-address",
    body_fields=(
        BodyField("mac_address", 6),
        BodyField("mac_address_index", 1),
        BodyField("address_type_and_operation", 1),
    ),
    encode_parameters=(
        EncodeParameter("--mac-address", "mac_address", value_type="mac"),
        EncodeParameter("--mac-address-index", "mac_address_index"),
        EncodeParameter("--address-type-and-operation", "address_type_and_operation"),
    ),
    _encode_body=_encode_set_mac_address_command_body,
    _decode_body=_decode_set_mac_address_command_body,
    _to_json=_set_mac_address_command_to_json,
    _human_body_lines=_set_mac_address_command_human_body_lines,
)


GET_CONTROLLER_PACKET_STATISTICS_RESPONSE_DESCRIPTOR = _statistics_response_descriptor(
    GetControllerPacketStatisticsResponse,
    PacketType.GET_CONTROLLER_PACKET_STATISTICS_RESPONSE,
    "Get Controller Packet Statistics",
    "get-controller-packet-statistics-response",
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
)


GET_NCSI_STATISTICS_RESPONSE_DESCRIPTOR = _statistics_response_descriptor(
    GetNcsiStatisticsResponse,
    PacketType.GET_NCSI_STATISTICS_RESPONSE,
    "Get NC-SI Statistics",
    "get-ncsi-statistics-response",
    (
        ("rx_commands", 4, "RX Commands"),
        ("dropped_commands", 4, "Dropped Commands"),
        ("command_type_errors", 4, "Command Type Errors"),
        ("command_checksum_errors", 4, "Command Checksum Errors"),
        ("rx_packets", 4, "RX Packets"),
        ("tx_packets", 4, "TX Packets"),
        ("tx_aen_packets", 4, "TX AEN Packets"),
    ),
)


GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE_DESCRIPTOR = _statistics_response_descriptor(
    GetNcsiPassThroughStatisticsResponse,
    PacketType.GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE,
    "Get NC-SI Pass-through Statistics",
    "get-ncsi-pass-through-statistics-response",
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
)


ENABLE_BROADCAST_FILTERING_COMMAND_DESCRIPTOR = _u32_command_descriptor(
    EnableBroadcastFilteringCommand,
    PacketType.ENABLE_BROADCAST_FILTERING_COMMAND,
    "Enable Broadcast Filtering",
    "enable-broadcast-filtering",
    _mode_command_human_body_lines("Broadcast Filtering Mode"),
)


ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND_DESCRIPTOR = _u32_command_descriptor(
    EnableGlobalMulticastFilteringCommand,
    PacketType.ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND,
    "Enable Global Multicast Filtering",
    "enable-global-multicast-filtering",
    _mode_command_human_body_lines("Global Multicast Filtering Mode"),
)


PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND_DESCRIPTOR = _opaque_standard_body_command_descriptor(
    PldmRequestOverNcsiOverRbtCommand,
    PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND,
    "PLDM Request over NC-SI over RBT",
    "pldm-request-over-ncsi-over-rbt",
)


PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE_DESCRIPTOR = _opaque_standard_body_response_descriptor(
    PldmRequestOverNcsiOverRbtResponse,
    PacketType.PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE,
    "PLDM Request over NC-SI over RBT",
    "pldm-request-over-ncsi-over-rbt-response",
)


QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE_DESCRIPTOR = _opaque_standard_body_response_descriptor(
    QueryPendingNcPldmRequestResponse,
    PacketType.QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE,
    "Query Pending NC PLDM Request",
    "query-pending-nc-pldm-request-response",
    allow_empty=True,
)


SEND_NC_PLDM_REPLY_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=SendNcPldmReplyResponse,
    packet_type=PacketType.SEND_NC_PLDM_REPLY_RESPONSE,
    kind="control_response",
    name="Send NC PLDM Reply",
    cli_name="send-nc-pldm-reply-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("reserved", 3, reserved=True),
        BodyField("pending_request", 1),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--pending-request", "pending_request"),
    ),
    _encode_body=_encode_send_nc_pldm_reply_response_body,
    _decode_body=_decode_send_nc_pldm_reply_response_body,
    _to_json=_send_nc_pldm_reply_response_to_json,
    _human_body_lines=_send_nc_pldm_reply_response_human_lines,
)


SEND_NC_PLDM_REPLY_COMMAND_DESCRIPTOR = _opaque_standard_body_command_descriptor(
    SendNcPldmReplyCommand,
    PacketType.SEND_NC_PLDM_REPLY_COMMAND,
    "Send NC PLDM Reply",
    "send-nc-pldm-reply",
)


OEM_CONTROL_COMMAND_DESCRIPTOR = PayloadDescriptor(
    model=OemControlCommand,
    packet_type=PacketType.OEM_COMMAND,
    kind="control_command",
    name="OEM",
    cli_name="oem-command",
    body_fields=(
        BodyField("reserved", 1, reserved=True),
        BodyField("iana_enterprise_number", 3),
        BodyField("raw_body", 1, repeated=True),
    ),
    encode_parameters=(
        EncodeParameter("--iana-enterprise-number", "iana_enterprise_number", wrapper=IanaEnterpriseNumber),
        EncodeParameter("--raw-body", "raw_body", value_type="hex"),
    ),
    _encode_body=_encode_oem_control_command_body,
    _decode_body=_decode_oem_control_command_body,
    _to_json=_oem_control_command_to_json,
    _human_body_lines=_oem_control_command_human_lines,
)


OEM_CONTROL_RESPONSE_DESCRIPTOR = PayloadDescriptor(
    model=OemControlResponse,
    packet_type=PacketType.OEM_RESPONSE,
    kind="control_response",
    name="OEM",
    cli_name="oem-response",
    body_fields=(
        BodyField("response_code", 2),
        BodyField("reason_code", 2),
        BodyField("reserved", 1, reserved=True),
        BodyField("iana_enterprise_number", 3),
        BodyField("raw_body", 1, repeated=True),
    ),
    encode_parameters=(
        EncodeParameter("--response-code", "response_code"),
        EncodeParameter("--reason-code", "reason_code"),
        EncodeParameter("--iana-enterprise-number", "iana_enterprise_number", wrapper=IanaEnterpriseNumber),
        EncodeParameter("--raw-body", "raw_body", value_type="hex"),
    ),
    _encode_body=_encode_oem_control_response_body,
    _decode_body=_decode_oem_control_response_body,
    _to_json=_oem_control_response_to_json,
    _human_body_lines=_oem_control_response_human_lines,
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
    SELECT_PACKAGE_COMMAND_DESCRIPTOR,
    DESELECT_PACKAGE_COMMAND_DESCRIPTOR,
    ENABLE_CHANNEL_COMMAND_DESCRIPTOR,
    DISABLE_CHANNEL_COMMAND_DESCRIPTOR,
    RESET_CHANNEL_COMMAND_DESCRIPTOR,
    ENABLE_CHANNEL_NETWORK_TX_COMMAND_DESCRIPTOR,
    DISABLE_CHANNEL_NETWORK_TX_COMMAND_DESCRIPTOR,
    AEN_ENABLE_COMMAND_DESCRIPTOR,
    GET_LINK_STATUS_COMMAND_DESCRIPTOR,
    GET_CAPABILITIES_COMMAND_DESCRIPTOR,
    GET_PARAMETERS_COMMAND_DESCRIPTOR,
    GET_CONTROLLER_PACKET_STATISTICS_COMMAND_DESCRIPTOR,
    GET_NCSI_STATISTICS_COMMAND_DESCRIPTOR,
    GET_NCSI_PASS_THROUGH_STATISTICS_COMMAND_DESCRIPTOR,
    GET_PACKAGE_STATUS_COMMAND_DESCRIPTOR,
    GET_PACKAGE_UUID_COMMAND_DESCRIPTOR,
    QUERY_PENDING_NC_PLDM_REQUEST_COMMAND_DESCRIPTOR,
    GET_MC_MAC_ADDRESS_COMMAND_DESCRIPTOR,
    SET_LINK_COMMAND_DESCRIPTOR,
    GET_LINK_STATUS_RESPONSE_DESCRIPTOR,
    GET_CAPABILITIES_RESPONSE_DESCRIPTOR,
    LINK_STATUS_CHANGE_AEN_DESCRIPTOR,
    CONFIGURATION_REQUIRED_AEN_DESCRIPTOR,
    HOST_DRIVER_STATUS_CHANGE_AEN_DESCRIPTOR,
    SET_VLAN_FILTER_COMMAND_DESCRIPTOR,
    ENABLE_VLAN_COMMAND_DESCRIPTOR,
    DISABLE_VLAN_COMMAND_DESCRIPTOR,
    SET_NCSI_FLOW_CONTROL_COMMAND_DESCRIPTOR,
    SET_MAC_ADDRESS_COMMAND_DESCRIPTOR,
    GET_CONTROLLER_PACKET_STATISTICS_RESPONSE_DESCRIPTOR,
    GET_NCSI_STATISTICS_RESPONSE_DESCRIPTOR,
    GET_NCSI_PASS_THROUGH_STATISTICS_RESPONSE_DESCRIPTOR,
    ENABLE_BROADCAST_FILTERING_COMMAND_DESCRIPTOR,
    DISABLE_BROADCAST_FILTERING_COMMAND_DESCRIPTOR,
    ENABLE_GLOBAL_MULTICAST_FILTERING_COMMAND_DESCRIPTOR,
    DISABLE_GLOBAL_MULTICAST_FILTERING_COMMAND_DESCRIPTOR,
    GET_VERSION_ID_COMMAND_DESCRIPTOR,
    GET_VERSION_ID_RESPONSE_DESCRIPTOR,
    GET_PARAMETERS_RESPONSE_DESCRIPTOR,
    GET_MC_MAC_ADDRESS_RESPONSE_DESCRIPTOR,
    GET_PACKAGE_STATUS_RESPONSE_DESCRIPTOR,
    GET_PACKAGE_UUID_RESPONSE_DESCRIPTOR,
    PLDM_REQUEST_OVER_NCSI_OVER_RBT_COMMAND_DESCRIPTOR,
    PLDM_REQUEST_OVER_NCSI_OVER_RBT_RESPONSE_DESCRIPTOR,
    QUERY_PENDING_NC_PLDM_REQUEST_RESPONSE_DESCRIPTOR,
    SEND_NC_PLDM_REPLY_COMMAND_DESCRIPTOR,
    SEND_NC_PLDM_REPLY_RESPONSE_DESCRIPTOR,
    OEM_CONTROL_COMMAND_DESCRIPTOR,
    OEM_CONTROL_RESPONSE_DESCRIPTOR,
    *SIMPLE_RESPONSE_DESCRIPTORS,
)
_DESCRIPTORS_BY_MODEL = {descriptor.model: descriptor for descriptor in _DESCRIPTORS}
_DESCRIPTORS_BY_PACKET_TYPE = {
    int(descriptor.packet_type): descriptor
    for descriptor in _DESCRIPTORS
    if descriptor.kind != "asynchronous_event_notification"
}
_AEN_DESCRIPTORS_BY_AEN_TYPE = {
    int(descriptor.aen_type): descriptor
    for descriptor in _DESCRIPTORS
    if descriptor.kind == "asynchronous_event_notification"
}
