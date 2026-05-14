from struct import pack, unpack

from ._payload_descriptors import (
    descriptor_for_aen_type_or_none,
    descriptor_for_model,
    descriptor_for_model_or_none,
    descriptor_for_packet_type_or_none,
)
from .errors import DecodeError, EncodeError, ValidationError
from .models import (
    ChannelId,
    DecodedPayload,
    InstanceId,
    PackageId,
    RawPayload,
    ResponseResult,
    WireChecksum,
)

HEADER_LENGTH = 16
CHECKSUM_LENGTH = 4
REVISION = 0x01


def encode_payload(payload, *, checksum_override=None):
    if descriptor_for_model_or_none(type(payload)) is not None:
        return _encode_descriptor_payload(payload, checksum_override)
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

    descriptor = descriptor_for_packet_type_or_none(packet_type)
    if descriptor is not None:
        try:
            payload = descriptor.decode_body(
                package_id,
                channel_id,
                instance_id,
                payload_bytes,
                strict=strict,
                diagnostics=diagnostics,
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
                name=descriptor.name,
                raw_body=payload_bytes,
            )
        return DecodedPayload(
            payload=payload,
            raw=data,
            wire_checksum=wire_checksum,
            diagnostics=tuple(diagnostics),
            trailing_bytes=trailing_bytes,
            response_result=getattr(payload, "response_result", None),
        )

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
        descriptor = descriptor_for_aen_type_or_none(aen_type)
        if descriptor is not None:
            payload = descriptor.decode_body(
                package_id,
                channel_id,
                instance_id,
                payload_bytes,
                strict=strict,
                diagnostics=diagnostics,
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
        response_result=getattr(payload, "response_result", None),
    )


def _encode_descriptor_payload(payload, checksum_override):
    descriptor = descriptor_for_model(type(payload))
    body = descriptor.encode_body(payload)
    header = _build_header(
        payload.instance_id,
        descriptor.packet_type,
        payload.package_id,
        payload.channel_id,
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
