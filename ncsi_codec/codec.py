from struct import pack, unpack

from .errors import DecodeError, EncodeError, ValidationError
from .models import (
    ChannelId,
    DecodedPayload,
    GetVersionIdCommand,
    GetVersionIdResponse,
    GetCapabilitiesCommand,
    GetCapabilitiesResponse,
    GetParametersCommand,
    GetParametersResponse,
    InstanceId,
    PackageId,
    PacketType,
    RawPayload,
    ResponseResult,
    WireChecksum,
)

HEADER_LENGTH = 16
CHECKSUM_LENGTH = 4
REVISION = 0x01


def encode_payload(payload, *, checksum_override=None):
    if isinstance(payload, GetVersionIdCommand):
        return _encode_get_version_id_command(payload, checksum_override)
    if isinstance(payload, GetCapabilitiesCommand):
        return _encode_empty_command(payload, PacketType.GET_CAPABILITIES_COMMAND, checksum_override)
    if isinstance(payload, GetParametersCommand):
        return _encode_empty_command(payload, PacketType.GET_PARAMETERS_COMMAND, checksum_override)
    if isinstance(payload, GetVersionIdResponse):
        return _encode_get_version_id_response(payload, checksum_override)
    if isinstance(payload, GetCapabilitiesResponse):
        return _encode_get_capabilities_response(payload, checksum_override)
    if isinstance(payload, GetParametersResponse):
        return _encode_get_parameters_response(payload, checksum_override)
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

    if packet_type == PacketType.GET_VERSION_ID_COMMAND:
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
            payload = RawPayload(
                package_id=package_id,
                channel_id=channel_id,
                instance_id=instance_id,
                packet_type=packet_type,
                name="Unknown AEN",
                raw_body=payload_bytes[4:],
                aen_type=payload_bytes[3],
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


def _encode_get_parameters_response(response, checksum_override):
    body = pack(
        "!HHB2xBBxHIIIBB2xI6sH",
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
        response.mac_address,
        response.vlan_tag,
    )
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


def _decode_get_parameters_response(package_id, channel_id, instance_id, payload_bytes):
    if len(payload_bytes) != 40:
        raise ValidationError("Get Parameters Control Response payload must be 40 bytes")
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
        mac_address,
        vlan_tag,
    ) = unpack("!HHB2xBBxHIIIBB2xI6sH", payload_bytes)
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
        mac_address=mac_address,
        vlan_tag=vlan_tag,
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
