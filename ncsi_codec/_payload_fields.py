from dataclasses import dataclass
from typing import Callable, Optional

from .errors import EncodeError, ValidationError
from .models import ResponseResult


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
    wrapper: Callable = None
    reserved_before: int = 0
    constant: Optional[int] = None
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


def body_fields_for_payload_fields(payload_fields):
    return tuple(
        body_field
        for field in payload_fields
        for body_field in body_fields_for_payload_field(field)
    )


def body_fields_for_payload_field(field):
    fields = []
    if field.reserved_before:
        fields.append(BodyField("reserved", field.reserved_before, reserved=True))
    if not field.repeated:
        fields.append(BodyField(field.name, field.width, label=field.human_label))
        return tuple(fields)
    fields.append(BodyField(field.count_name or field.name + "_count", 1))
    if field.reserved_after_count:
        fields.append(BodyField("reserved", field.reserved_after_count, reserved=True))
    fields.append(BodyField(field.name, field.width, label=field.human_label, repeated=True))
    return tuple(fields)


def encode_parameters_for_payload_fields(payload_fields, *, include_constants=True):
    return tuple(
        EncodeParameter(
            field.option,
            field.name,
            value_type=field.value_type,
            wrapper=field.wrapper,
            repeated=field.repeated,
        )
        for field in payload_fields
        if include_constants or field.constant is None
    )


def encode_payload_field_response_body(descriptor, payload):
    response_result = getattr(payload, "response_result", ResponseResult(0, 0))
    body = response_result.code.to_bytes(2, "big") + response_result.reason.to_bytes(2, "big")
    return body + encode_payload_field_body(descriptor, payload)


def encode_payload_field_command_body(descriptor, payload):
    return encode_payload_field_body(descriptor, payload)


def encode_payload_field_body(descriptor, payload):
    body = b""
    for field in descriptor.payload_fields:
        body += b"\x00" * field.reserved_before
        value = field.constant if field.constant is not None else getattr(payload, field.name)
        if field.repeated:
            body += encode_payload_field_count(field, value)
            for item in value:
                body += encode_payload_field_value(field, item)
        else:
            body += encode_payload_field_value(field, value)
    return body


def decode_payload_field_command_body(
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
        raise ValidationError(
            "%s Control Command payload must be %d bytes" % (descriptor.name, descriptor.body_length)
        )
    if len(body) != descriptor.body_length:
        if strict:
            raise ValidationError(
                "%s Control Command payload must be %d bytes" % (descriptor.name, descriptor.body_length)
            )
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    kwargs, _offset = decode_payload_fields(descriptor, body, 0, strict=strict, diagnostics=diagnostics)
    return descriptor.model(package_id, channel_id, instance_id, **kwargs)


def decode_payload_field_response_body(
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
        raise ValidationError(
            "%s Control Response payload must be %d bytes" % (descriptor.name, descriptor.body_length)
        )
    has_repeated_fields = any(field.repeated for field in descriptor.payload_fields)
    if len(body) != descriptor.body_length and not has_repeated_fields:
        if strict:
            raise ValidationError(
                "%s Control Response payload must be %d bytes" % (descriptor.name, descriptor.body_length)
            )
        if diagnostics is not None:
            diagnostics.append("invalid known body length")
    response_code = int.from_bytes(body[:2], "big")
    reason_code = int.from_bytes(body[2:4], "big")
    kwargs = {
        "package_id": package_id,
        "channel_id": channel_id,
        "instance_id": instance_id,
        "response_result": ResponseResult(response_code, reason_code),
    }
    field_kwargs, _offset = decode_payload_fields(
        descriptor,
        body,
        4,
        strict=strict,
        diagnostics=diagnostics,
    )
    kwargs.update(field_kwargs)
    return descriptor.model(**kwargs)


def decode_payload_fields(descriptor, body, offset, *, strict=True, diagnostics=None):
    kwargs = {}
    for field in descriptor.payload_fields:
        if body[offset : offset + field.reserved_before] != b"\x00" * field.reserved_before:
            if strict:
                raise ValidationError("%s reserved fields must be zero" % descriptor.name)
            if diagnostics is not None:
                diagnostics.append(
                    "reserved command fields"
                    if descriptor.kind == "control_command"
                    else "reserved response fields"
                )
        offset += field.reserved_before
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
                    raise ValidationError(
                        "%s Control Response payload length does not match list counts" % descriptor.name
                    )
                if diagnostics is not None:
                    diagnostics.append("list count fields do not match body length")
            list_bytes = body[offset:expected_length]
            kwargs[field.name] = tuple(
                decode_payload_field_value(field, list_bytes[index : index + field.width])
                for index in range(0, len(list_bytes), field.width)
                if len(list_bytes[index : index + field.width]) == field.width
            )
            offset = expected_length
        else:
            value = decode_payload_field_value(field, body[offset : offset + field.width])
            if field.constant is not None and value != field.constant:
                if strict:
                    raise ValidationError("%s fields must match descriptor constants" % descriptor.name)
                if diagnostics is not None:
                    diagnostics.append("reserved AEN fields")
            elif field.constant is None:
                kwargs[field.name] = value
            offset += field.width
    return kwargs, offset


def encode_payload_field_count(field, values):
    count = len(values)
    validate_uint(field.count_name or field.name + "_count", count, 1)
    return count.to_bytes(1, "big") + b"\x00" * field.reserved_after_count


def encode_payload_field_value(field, value):
    if field.value_type == "mac":
        if len(value) != field.width:
            raise EncodeError("%s entries must be exactly %d bytes" % (field.name, field.width))
        return value
    if field.wrapper is not None:
        value = value.raw
    validate_uint(field.name, value, field.width)
    return value.to_bytes(field.width, "big")


def decode_payload_field_value(field, value):
    if field.value_type == "mac":
        return value
    decoded = int.from_bytes(value, "big")
    if field.wrapper is not None:
        return field.wrapper(decoded)
    return decoded


def validate_uint(name, value, width):
    if not 0 <= value < (1 << (width * 8)):
        raise EncodeError("%s must fit in %d bytes" % (name, width))
    return value


def payload_field_response_to_json(descriptor, payload):
    result = simple_response_to_json(descriptor, payload)
    result.update(payload_fields_to_json(descriptor, payload))
    return result


def command_payload_fields_to_json(descriptor, payload):
    result = command_to_json(descriptor, payload)
    result.update(payload_fields_to_json(descriptor, payload))
    return result


def command_to_json(descriptor, _payload):
    return {"kind": descriptor.kind, "name": descriptor.name}


def simple_response_to_json(descriptor, payload):
    return {
        "kind": descriptor.kind,
        "name": descriptor.name,
        "response_result": {
            "code": payload.response_result.code,
            "reason": payload.response_result.reason,
        },
    }


def payload_fields_to_json(descriptor, payload):
    result = {}
    for field in descriptor.payload_fields:
        value = field.constant if field.constant is not None else getattr(payload, field.name)
        if field.repeated and field.presentation == "bytes_hex":
            result[field.name + "_hex"] = [item.hex() for item in value]
        elif field.presentation == "bitfield":
            result[field.name] = bitfield_to_json(value)
        elif field.presentation == "bytes_hex":
            result[field.name + "_hex"] = value.hex()
        else:
            result[field.name] = value
    return result


def payload_field_response_human_body_lines(descriptor, payload):
    lines = [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
    ]
    lines.extend(payload_field_body_lines(descriptor, payload))
    return lines


def payload_field_body_lines(descriptor, payload):
    lines = []
    for field in descriptor.payload_fields:
        value = field.constant if field.constant is not None else getattr(payload, field.name)
        if field.repeated and field.presentation == "bytes_hex":
            lines.append("%s: %s" % (field.human_label, format_hex_list(value)))
        elif field.presentation == "bitfield":
            lines.extend(bitfield_human_body_lines(field.human_label, value))
        elif field.presentation == "hex":
            lines.append("%s: 0x%s" % (field.human_label, value.to_bytes(field.width, "big").hex()))
        elif field.presentation == "bytes_hex":
            lines.append("%s: %s" % (field.human_label, value.hex()))
        else:
            lines.append("%s: %d" % (field.human_label, value))
    return lines


def bitfield_to_json(value):
    return {
        "raw": value.raw,
        "known_flags": list(value.known_flags),
        "unknown_mask": value.unknown_mask,
    }


def bitfield_human_body_lines(label, value):
    return [
        "%s: 0x%08x" % (label, value.raw),
        "Known %s Flags: %s" % (label, format_flags(value.known_flags)),
        "Unknown %s Mask: 0x%08x" % (label, value.unknown_mask),
    ]


def format_flags(flags):
    if flags:
        return ", ".join(flags)
    return "none"


def format_hex_list(values):
    if values:
        return ", ".join(value.hex() for value in values)
    return "none"
