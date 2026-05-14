import argparse
import json
import sys

from ._payload_descriptors import descriptor_for_model, descriptors
from .codec import decode_payload, encode_payload
from .ethernet import unwrap_ethernet_frame, wrap_ethernet_frame
from .errors import NcsiCodecError
from .models import (
    ChannelId,
    InstanceId,
    PackageId,
    RawPayload,
    ResponseResult,
)


def main(argv=None):
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        if args.action == "encode":
            output = _run_encode(args)
        elif args.action == "decode":
            output = _run_decode(args)
        elif args.action == "ethernet-wrap":
            output = _run_ethernet_wrap(args)
        elif args.action == "ethernet-unwrap":
            output = _run_ethernet_unwrap(args)
        else:
            parser.error("missing action")
        print(output)
        return 0
    except (NcsiCodecError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


def _build_parser():
    parser = argparse.ArgumentParser(prog="ncsi-codec")
    actions = parser.add_subparsers(dest="action", required=True)

    encode = actions.add_parser("encode")
    encode_commands = encode.add_subparsers(dest="command", required=True)
    for descriptor in descriptors():
        _add_descriptor_encode_parser(encode_commands, descriptor)

    raw_command = encode_commands.add_parser("raw-command")
    raw_command.add_argument("--type", type=_parse_int, required=True)
    raw_command.add_argument("--package-id", type=int, required=True)
    raw_command.add_argument("--channel-id", type=int, required=True)
    raw_command.add_argument("--instance-id", type=int, required=True)
    raw_command.add_argument("--body", required=True)
    raw_command.add_argument("--checksum-override", type=_parse_int)

    raw_response = encode_commands.add_parser("raw-response")
    raw_response.add_argument("--type", type=_parse_int, required=True)
    raw_response.add_argument("--package-id", type=int, required=True)
    raw_response.add_argument("--channel-id", type=int, required=True)
    raw_response.add_argument("--instance-id", type=int, required=True)
    raw_response.add_argument("--response-code", type=_parse_int, required=True)
    raw_response.add_argument("--reason-code", type=_parse_int, required=True)
    raw_response.add_argument("--body", required=True)
    raw_response.add_argument("--checksum-override", type=_parse_int)

    raw_aen = encode_commands.add_parser("raw-aen")
    raw_aen.add_argument("--aen-type", type=_parse_int, required=True)
    raw_aen.add_argument("--package-id", type=int, required=True)
    raw_aen.add_argument("--channel-id", type=int, required=True)
    raw_aen.add_argument("--instance-id", type=int, required=True)
    raw_aen.add_argument("--body", required=True)
    raw_aen.add_argument("--checksum-override", type=_parse_int)

    decode = actions.add_parser("decode")
    input_source = decode.add_mutually_exclusive_group(required=True)
    input_source.add_argument("--hex", dest="hex_input")
    input_source.add_argument("--file", dest="file_input")
    input_source.add_argument("--stdin", action="store_true", dest="stdin_input")
    decode.add_argument("--input-format", choices=("raw", "hex"))
    decode.add_argument("--json", action="store_true")
    decode.add_argument("--lenient", action="store_true")

    ethernet_wrap = actions.add_parser("ethernet-wrap")
    ethernet_wrap.add_argument("--hex", dest="hex_input", required=True)
    ethernet_wrap.add_argument("--destination-mac", required=True)
    ethernet_wrap.add_argument("--source-mac", required=True)
    ethernet_wrap.add_argument("--vlan-id", type=_parse_int)

    ethernet_unwrap = actions.add_parser("ethernet-unwrap")
    ethernet_unwrap.add_argument("--hex", dest="hex_input", required=True)
    ethernet_unwrap.add_argument("--decode", action="store_true")
    ethernet_unwrap.add_argument("--json", action="store_true")

    return parser


def _add_identifiers(command):
    command.add_argument("--package-id", type=int, required=True)
    command.add_argument("--channel-id", type=int, required=True)
    command.add_argument("--instance-id", type=int, required=True)
    command.add_argument("--checksum-override", type=_parse_int)
    command.add_argument("--pretty", action="store_true")


def _add_descriptor_encode_parser(commands, descriptor):
    command = commands.add_parser(descriptor.cli_name)
    _add_identifiers(command)
    for parameter in descriptor.encode_parameters:
        value_type = _descriptor_parameter_type(parameter)
        if parameter.repeated:
            command.add_argument(parameter.option, dest=parameter.dest, type=value_type, action="append", default=[])
        else:
            command.add_argument(parameter.option, dest=parameter.dest, type=value_type, required=True)


def _descriptor_parameter_type(parameter):
    if parameter.value_type == "hex":
        return _parse_hex
    if parameter.value_type == "mac":
        return _parse_mac_address
    return _parse_int


def _run_encode(args):
    if args.command in _DESCRIPTOR_ENCODE_COMMANDS:
        payload = _payload_from_descriptor_args(_DESCRIPTOR_ENCODE_COMMANDS[args.command], args)
    elif args.command == "raw-command":
        payload = RawPayload(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            packet_type=args.type,
            name="Unknown Control Command",
            raw_body=_parse_hex(args.body),
        )
    elif args.command == "raw-response":
        payload = RawPayload(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            packet_type=args.type,
            name="Unknown Control Response",
            raw_body=_parse_hex(args.body),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "raw-aen":
        payload = RawPayload(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            packet_type=0xFF,
            name="Unknown AEN",
            raw_body=_parse_hex(args.body),
            aen_type=args.aen_type,
        )
    else:
        raise ValueError("unsupported encode command")
    encoded = encode_payload(payload, checksum_override=args.checksum_override)
    if getattr(args, "pretty", False):
        return " ".join("%02x" % byte for byte in encoded)
    return encoded.hex()


def _payload_from_descriptor_args(descriptor, args):
    kwargs = {
        "package_id": PackageId(args.package_id),
        "channel_id": ChannelId(args.channel_id),
        "instance_id": InstanceId(args.instance_id),
    }
    body_values = {
        parameter.dest: _descriptor_argument_value(parameter, getattr(args, parameter.dest))
        for parameter in descriptor.encode_parameters
    }
    if descriptor.kind == "control_response" and "response_code" in body_values:
        kwargs["response_result"] = ResponseResult(
            body_values.pop("response_code"),
            body_values.pop("reason_code"),
        )
    kwargs.update(body_values)
    return descriptor.model(**kwargs)


def _descriptor_argument_value(parameter, value):
    if parameter.repeated:
        value = tuple(value)
    if parameter.wrapper is not None:
        return parameter.wrapper(value)
    return value


def _run_decode(args):
    payload = decode_payload(_read_decode_input(args), strict=not args.lenient)
    if args.json:
        return json.dumps(_decoded_to_json_dict(payload), sort_keys=True)
    return _decoded_to_human_text(payload)


def _run_ethernet_wrap(args):
    frame = wrap_ethernet_frame(
        _parse_hex(args.hex_input),
        destination_mac=args.destination_mac,
        source_mac=args.source_mac,
        vlan_id=args.vlan_id,
    )
    return frame.hex()


def _run_ethernet_unwrap(args):
    frame_info = unwrap_ethernet_frame(_parse_hex(args.hex_input))
    if args.decode:
        decoded_payload = decode_payload(frame_info.payload)
        if args.json:
            return json.dumps(
                {
                    "ethernet": _ethernet_frame_info_to_json(frame_info),
                    "payload": _decoded_to_json_dict(decoded_payload),
                },
                sort_keys=True,
            )
        return _decoded_to_human_text(decoded_payload)
    if args.json:
        return json.dumps(_ethernet_frame_info_to_json(frame_info), sort_keys=True)
    return frame_info.payload.hex()


def _ethernet_frame_info_to_json(frame_info):
    return {
        "destination_mac": frame_info.destination_mac,
        "source_mac": frame_info.source_mac,
        "vlan_id": frame_info.vlan_id,
        "payload_hex": frame_info.payload.hex(),
    }


def _read_decode_input(args):
    if args.hex_input is not None:
        return _parse_hex(args.hex_input)
    if args.input_format is None:
        raise ValueError("--input-format is required with --file or --stdin")
    if args.file_input is not None:
        with open(args.file_input, "rb") as payload_file:
            data = payload_file.read()
    else:
        data = sys.stdin.buffer.read()
    if args.input_format == "raw":
        return data
    return _parse_hex(data.decode("ascii"))


def _parse_hex(value):
    compact = "".join(value.replace("0x", "").replace("0X", "").split())
    compact = compact.replace(":", "").replace("-", "")
    return bytes.fromhex(compact)


def _parse_mac_address(value):
    mac_address = _parse_hex(value)
    if len(mac_address) != 6:
        raise ValueError("MAC address must contain exactly 6 bytes")
    return mac_address


def _parse_int(value):
    return int(value, 0)


def _decoded_to_json_dict(decoded):
    payload = decoded.payload
    result = {
        "package_id": payload.package_id.value,
        "channel_id": payload.channel_id.value,
        "instance_id": payload.instance_id.value,
        "raw_hex": decoded.raw.hex(),
        "wire_checksum": {
            "value": decoded.wire_checksum.value,
            "hex": _u32_hex(decoded.wire_checksum.value),
            "calculated_hex": _u32_hex(decoded.wire_checksum.calculated),
            "valid": decoded.wire_checksum.valid,
        },
        "diagnostics": list(decoded.diagnostics),
        "trailing_bytes_hex": decoded.trailing_bytes.hex(),
    }
    if isinstance(payload, _DESCRIPTOR_MODELS):
        result.update(descriptor_for_model(type(payload)).to_json(payload))
    elif isinstance(payload, RawPayload):
        raw = {
            "kind": "raw_payload",
            "name": payload.name,
            "packet_type": payload.packet_type,
            "raw_body_hex": payload.raw_body.hex(),
        }
        if payload.response_result is not None:
            raw["response_result"] = {
                "code": payload.response_result.code,
                "reason": payload.response_result.reason,
            }
        if payload.aen_type is not None:
            raw["aen_type"] = payload.aen_type
        result.update(raw)
    return result


def _decoded_to_human_text(decoded):
    payload = decoded.payload
    lines = []
    if isinstance(payload, _DESCRIPTOR_MODELS):
        lines.append(descriptor_for_model(type(payload)).human_header())
    else:
        lines.append("Raw Payload: %s" % payload.name)
    lines.extend(
        [
            "Package ID: %d" % payload.package_id.value,
            "Channel ID: %d" % payload.channel_id.value,
            "Instance ID: %d" % payload.instance_id.value,
            "Wire Checksum: 0x%s (%s)"
            % (_u32_hex(decoded.wire_checksum.value), "valid" if decoded.wire_checksum.valid else "invalid"),
            "Raw Payload: %s" % decoded.raw.hex(),
        ]
    )
    if isinstance(payload, _DESCRIPTOR_MODELS):
        lines.extend(descriptor_for_model(type(payload)).human_body_lines(payload))
    elif isinstance(payload, RawPayload):
        lines.append("Raw Body: %s" % payload.raw_body.hex())
    if decoded.trailing_bytes:
        lines.append("Trailing Bytes: %s" % decoded.trailing_bytes.hex())
    if decoded.diagnostics:
        lines.append("Diagnostics: %s" % ", ".join(decoded.diagnostics))
    return "\n".join(lines)


def _u32_hex(value):
    return "%08x" % value


_DESCRIPTOR_ENCODE_COMMANDS = {descriptor.cli_name: descriptor for descriptor in descriptors()}
_DESCRIPTOR_MODELS = tuple(descriptor.model for descriptor in descriptors())
