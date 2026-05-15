import json
import subprocess
import sys

import pytest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptor_for_model, descriptors
from ncsi_codec.models import (
    ClearInitialStateCommand,
    ConfigurationRequiredAen,
    DisableChannelResponse,
    EnableBroadcastFilteringCommand,
    EnableVlanCommand,
    GetMcMacAddressResponse,
    GetLinkStatusResponse,
    GetNcsiStatisticsResponse,
    GetPackageStatusResponse,
    HostDriverStatusFlags,
    HostNetworkControllerDriverStatusChangeAen,
    LinkStatusFlags,
    ResponseResult,
    SetLinkCommand,
    SetMacAddressCommand,
)


ORDINARY_MODELED_PAYLOAD_CASES = (
    {
        "model": ClearInitialStateCommand,
        "payload": ClearInitialStateCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        ),
        "name": "Clear Initial State",
        "body_shape_name": "empty command",
        "kind": "control_command",
        "cli_name": "clear-initial-state",
        "body_shape": (),
        "encode_parameters": (),
        "payload_fields": (),
        "body_hex": "",
        "cli_body_args": (),
        "json_fields": {
            "kind": "control_command",
            "name": "Clear Initial State",
        },
        "human_lines": (
            "Control Command: Clear Initial State",
        ),
    },
    {
        "model": EnableVlanCommand,
        "payload": EnableVlanCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mode=3,
        ),
        "name": "Enable VLAN",
        "body_shape_name": "reserved-plus-byte command",
        "kind": "control_command",
        "cli_name": "enable-vlan",
        "body_shape": (
            ("reserved", 3, True, False),
            ("mode", 1, False, False),
        ),
        "encode_parameters": ("--mode",),
        "payload_fields": (("mode", 1, "decimal"),),
        "body_hex": "00000003",
        "cli_body_args": ("--mode", "3"),
        "json_fields": {
            "kind": "control_command",
            "name": "Enable VLAN",
            "mode": 3,
        },
        "human_lines": (
            "Control Command: Enable VLAN",
            "VLAN Mode: 3",
        ),
    },
    {
        "model": EnableBroadcastFilteringCommand,
        "payload": EnableBroadcastFilteringCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mode=0x11223344,
        ),
        "name": "Enable Broadcast Filtering",
        "body_shape_name": "u32 command",
        "kind": "control_command",
        "cli_name": "enable-broadcast-filtering",
        "body_shape": (("mode", 4, False, False),),
        "encode_parameters": ("--mode",),
        "payload_fields": (),
        "body_hex": "11223344",
        "cli_body_args": ("--mode", "0x11223344"),
        "json_fields": {
            "kind": "control_command",
            "name": "Enable Broadcast Filtering",
            "mode": 0x11223344,
        },
        "human_lines": (
            "Control Command: Enable Broadcast Filtering",
            "Broadcast Filtering Mode: 0x11223344",
        ),
    },
    {
        "model": SetLinkCommand,
        "payload": SetLinkCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_mode=1,
            oem_link_mode=2,
        ),
        "name": "Set Link",
        "body_shape_name": "fixed-field command",
        "kind": "control_command",
        "cli_name": "set-link",
        "body_shape": (
            ("link_mode", 4, False, False),
            ("oem_link_mode", 4, False, False),
        ),
        "encode_parameters": ("--link-mode", "--oem-link-mode"),
        "payload_fields": (
            ("link_mode", 4, "hex"),
            ("oem_link_mode", 4, "hex"),
        ),
        "body_hex": "0000000100000002",
        "cli_body_args": ("--link-mode", "1", "--oem-link-mode", "2"),
        "json_fields": {
            "kind": "control_command",
            "name": "Set Link",
            "link_mode": 1,
            "oem_link_mode": 2,
        },
        "human_lines": (
            "Control Command: Set Link",
            "Link Mode: 0x00000001",
            "OEM Link Mode: 0x00000002",
        ),
    },
    {
        "model": SetMacAddressCommand,
        "payload": SetMacAddressCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_address=b"\x0a\x0b\x0c\x0d\x0e\x0f",
            mac_address_index=5,
            address_type_and_operation=1,
        ),
        "name": "Set MAC Address",
        "body_shape_name": "byte-string command",
        "kind": "control_command",
        "cli_name": "set-mac-address",
        "body_shape": (
            ("mac_address", 6, False, False),
            ("mac_address_index", 1, False, False),
            ("address_type_and_operation", 1, False, False),
        ),
        "encode_parameters": ("--mac-address", "--mac-address-index", "--address-type-and-operation"),
        "payload_fields": (
            ("mac_address", 6, "bytes_hex"),
            ("mac_address_index", 1, "decimal"),
            ("address_type_and_operation", 1, "hex"),
        ),
        "body_hex": "0a0b0c0d0e0f0501",
        "cli_body_args": (
            "--mac-address", "0a:0b:0c:0d:0e:0f",
            "--mac-address-index", "5",
            "--address-type-and-operation", "1",
        ),
        "json_fields": {
            "kind": "control_command",
            "name": "Set MAC Address",
            "mac_address_hex": "0a0b0c0d0e0f",
            "mac_address_index": 5,
            "address_type_and_operation": 1,
        },
        "human_lines": (
            "Control Command: Set MAC Address",
            "MAC Address: 0a0b0c0d0e0f",
            "MAC Address Index: 5",
            "Address Type And Operation: 0x01",
        ),
    },
    {
        "model": DisableChannelResponse,
        "payload": DisableChannelResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=1, reason=2),
        ),
        "name": "Disable Channel",
        "body_shape_name": "simple response",
        "kind": "control_response",
        "cli_name": "disable-channel-response",
        "body_shape": (
            ("response_code", 2, False, False),
            ("reason_code", 2, False, False),
        ),
        "encode_parameters": ("--response-code", "--reason-code"),
        "payload_fields": (),
        "body_hex": "00010002",
        "cli_body_args": ("--response-code", "1", "--reason-code", "2"),
        "json_fields": {
            "kind": "control_response",
            "name": "Disable Channel",
            "response_result": {"code": 1, "reason": 2},
        },
        "human_lines": (
            "Control Response: Disable Channel",
            "Response Code: 1",
            "Reason Code: 2",
        ),
    },
    {
        "model": GetPackageStatusResponse,
        "payload": GetPackageStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            hardware_arbitration_status=0x11223344,
        ),
        "name": "Get Package Status",
        "body_shape_name": "fixed-field response",
        "kind": "control_response",
        "cli_name": "get-package-status-response",
        "body_shape": (
            ("response_code", 2, False, False),
            ("reason_code", 2, False, False),
            ("hardware_arbitration_status", 4, False, False),
        ),
        "encode_parameters": ("--hardware-arbitration-status",),
        "payload_fields": (("hardware_arbitration_status", 4, "hex"),),
        "body_hex": "0000000011223344",
        "cli_body_args": ("--hardware-arbitration-status", "0x11223344"),
        "json_fields": {
            "kind": "control_response",
            "name": "Get Package Status",
            "response_result": {"code": 0, "reason": 0},
            "hardware_arbitration_status": 0x11223344,
        },
        "human_lines": (
            "Control Response: Get Package Status",
            "Response Code: 0",
            "Reason Code: 0",
            "Hardware Arbitration Status: 0x11223344",
        ),
    },
    {
        "model": GetLinkStatusResponse,
        "payload": GetLinkStatusResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_status=LinkStatusFlags(0x80000001),
            other_indications=0x40000000,
            oem_link_status=0x12345678,
        ),
        "name": "Get Link Status",
        "body_shape_name": "bitfield response",
        "kind": "control_response",
        "cli_name": "get-link-status-response",
        "body_shape": (
            ("response_code", 2, False, False),
            ("reason_code", 2, False, False),
            ("link_status", 4, False, False),
            ("other_indications", 4, False, False),
            ("oem_link_status", 4, False, False),
        ),
        "encode_parameters": ("--link-status", "--other-indications", "--oem-link-status"),
        "payload_fields": (
            ("link_status", 4, "bitfield"),
            ("other_indications", 4, "hex"),
            ("oem_link_status", 4, "hex"),
        ),
        "body_hex": "00000000800000014000000012345678",
        "cli_body_args": (
            "--link-status", "0x80000001",
            "--other-indications", "0x40000000",
            "--oem-link-status", "0x12345678",
        ),
        "json_fields": {
            "kind": "control_response",
            "name": "Get Link Status",
            "response_result": {"code": 0, "reason": 0},
            "link_status": {
                "raw": 0x80000001,
                "known_flags": ["link_up"],
                "unknown_mask": 0x80000000,
            },
            "other_indications": 0x40000000,
            "oem_link_status": 0x12345678,
        },
        "human_lines": (
            "Control Response: Get Link Status",
            "Known Link Status Flags: link_up",
            "Unknown Link Status Mask: 0x80000000",
            "Other Indications: 0x40000000",
            "OEM Link Status: 0x12345678",
        ),
    },
    {
        "model": GetNcsiStatisticsResponse,
        "payload": GetNcsiStatisticsResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            rx_commands=1,
            dropped_commands=2,
            command_type_errors=3,
            command_checksum_errors=4,
            rx_packets=5,
            tx_packets=6,
            tx_aen_packets=7,
        ),
        "name": "Get NC-SI Statistics",
        "body_shape_name": "statistics response",
        "kind": "control_response",
        "cli_name": "get-ncsi-statistics-response",
        "body_shape": (
            ("response_code", 2, False, False),
            ("reason_code", 2, False, False),
            ("rx_commands", 4, False, False),
            ("dropped_commands", 4, False, False),
            ("command_type_errors", 4, False, False),
            ("command_checksum_errors", 4, False, False),
            ("rx_packets", 4, False, False),
            ("tx_packets", 4, False, False),
            ("tx_aen_packets", 4, False, False),
        ),
        "encode_parameters": (
            "--response-code",
            "--reason-code",
            "--rx-commands",
            "--dropped-commands",
            "--command-type-errors",
            "--command-checksum-errors",
            "--rx-packets",
            "--tx-packets",
            "--tx-aen-packets",
        ),
        "payload_fields": (),
        "body_hex": "0000000000000001000000020000000300000004000000050000000600000007",
        "cli_body_args": (
            "--response-code", "0",
            "--reason-code", "0",
            "--rx-commands", "1",
            "--dropped-commands", "2",
            "--command-type-errors", "3",
            "--command-checksum-errors", "4",
            "--rx-packets", "5",
            "--tx-packets", "6",
            "--tx-aen-packets", "7",
        ),
        "json_fields": {
            "kind": "control_response",
            "name": "Get NC-SI Statistics",
            "response_result": {"code": 0, "reason": 0},
            "rx_commands": 1,
            "tx_aen_packets": 7,
        },
        "human_lines": (
            "Control Response: Get NC-SI Statistics",
            "RX Commands: 1",
            "TX AEN Packets: 7",
        ),
    },
    {
        "model": GetMcMacAddressResponse,
        "payload": GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_addresses=(
                b"\x0a\x0b\x0c\x0d\x0e\x0f",
                b"\x1a\x1b\x1c\x1d\x1e\x1f",
            ),
        ),
        "name": "Get MC MAC Address",
        "body_shape_name": "repeated-field response",
        "kind": "control_response",
        "cli_name": "get-mc-mac-address-response",
        "body_shape": (
            ("response_code", 2, False, False),
            ("reason_code", 2, False, False),
            ("address_count", 1, False, False),
            ("reserved", 3, True, False),
            ("mac_addresses", 6, False, True),
        ),
        "encode_parameters": ("--mac-address",),
        "payload_fields": (("mac_addresses", 6, "bytes_hex"),),
        "body_hex": "00000000020000000a0b0c0d0e0f1a1b1c1d1e1f",
        "cli_body_args": (
            "--mac-address", "0a:0b:0c:0d:0e:0f",
            "--mac-address", "1a:1b:1c:1d:1e:1f",
        ),
        "json_fields": {
            "kind": "control_response",
            "name": "Get MC MAC Address",
            "response_result": {"code": 0, "reason": 0},
            "mac_addresses_hex": ["0a0b0c0d0e0f", "1a1b1c1d1e1f"],
        },
        "human_lines": (
            "Control Response: Get MC MAC Address",
            "MAC Addresses: 0a0b0c0d0e0f, 1a1b1c1d1e1f",
        ),
    },
    {
        "model": ConfigurationRequiredAen,
        "payload": ConfigurationRequiredAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        ),
        "name": "Configuration Required",
        "body_shape_name": "ordinary AEN constant body",
        "kind": "asynchronous_event_notification",
        "cli_name": "configuration-required-aen",
        "body_shape": (
            ("reserved", 3, True, False),
            ("aen_type", 1, False, False),
        ),
        "encode_parameters": (),
        "payload_fields": (("aen_type", 1, "decimal"),),
        "body_hex": "00000001",
        "cli_body_args": (),
        "json_fields": {
            "kind": "asynchronous_event_notification",
            "name": "Configuration Required",
            "aen_type": 1,
        },
        "human_lines": (
            "Asynchronous Event Notification: Configuration Required",
            "AEN Type: 1",
        ),
    },
    {
        "model": HostNetworkControllerDriverStatusChangeAen,
        "payload": HostNetworkControllerDriverStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            host_driver_status=HostDriverStatusFlags(0x80000001),
        ),
        "name": "Host Network Controller Driver Status Change",
        "body_shape_name": "ordinary AEN bitfield body",
        "kind": "asynchronous_event_notification",
        "cli_name": "host-driver-status-change-aen",
        "body_shape": (
            ("reserved", 3, True, False),
            ("aen_type", 1, False, False),
            ("host_driver_status", 4, False, False),
        ),
        "encode_parameters": ("--host-driver-status",),
        "payload_fields": (
            ("aen_type", 1, "decimal"),
            ("host_driver_status", 4, "bitfield"),
        ),
        "body_hex": "0000000280000001",
        "cli_body_args": ("--host-driver-status", "0x80000001"),
        "json_fields": {
            "kind": "asynchronous_event_notification",
            "name": "Host Network Controller Driver Status Change",
            "aen_type": 2,
            "host_driver_status": {
                "raw": 0x80000001,
                "known_flags": ["host_driver_ready"],
                "unknown_mask": 0x80000000,
            },
        },
        "human_lines": (
            "Asynchronous Event Notification: Host Network Controller Driver Status Change",
            "AEN Type: 2",
            "Known Host Driver Status Flags: host_driver_ready",
            "Unknown Host Driver Status Mask: 0x80000000",
        ),
    },
)


def _contract_id(case):
    return "%s %s" % (case["name"], case["body_shape_name"])


def _validation_id(case):
    return "%s %s validation" % (case["name"], case["body_shape_name"])


def _run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ncsi_codec", *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def _encode_cli_payload(case):
    return _run_cli(
        "encode",
        case["cli_name"],
        "--package-id", "1",
        "--channel-id", "2",
        "--instance-id", "42",
        *case["cli_body_args"],
    )


BODY_VALIDATION_CONTRACT_CASES = (
    {
        "model": EnableVlanCommand,
        "name": "Enable VLAN",
        "body_shape_name": "reserved-plus-byte command",
        "body": bytes.fromhex("00000103"),
        "diagnostics": ["reserved command fields"],
        "decoded_payload": EnableVlanCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mode=3,
        ),
    },
    {
        "model": GetMcMacAddressResponse,
        "name": "Get MC MAC Address",
        "body_shape_name": "repeated-field response",
        "body": bytes.fromhex("00000000020000000a0b0c0d0e0f"),
        "diagnostics": ["list count fields do not match body length"],
        "decoded_payload": GetMcMacAddressResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            mac_addresses=(b"\x0a\x0b\x0c\x0d\x0e\x0f",),
        ),
    },
)


class DescriptorContractTests:
    def test_descriptor_contract_matrix_covers_migrated_ordinary_payloads(self):
        covered_models = {case["model"] for case in ORDINARY_MODELED_PAYLOAD_CASES}
        migrated_models = {
            descriptor.model
            for descriptor in descriptors()
            if descriptor.payload_fields
        }

        assert migrated_models <= covered_models

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_names_payload_and_body_shape(self, case):
        descriptor = descriptor_for_model(case["model"])

        assert descriptor.name == case["name"]
        assert descriptor.kind == case["kind"]
        assert descriptor.cli_name == case["cli_name"]
        assert tuple((field.name, field.width, field.reserved, field.repeated) for field in descriptor.body_fields) == \
            case["body_shape"]
        assert tuple(parameter.option for parameter in descriptor.encode_parameters) == \
            case["encode_parameters"]
        assert tuple((field.name, field.width, field.presentation) for field in descriptor.payload_fields) == \
            case["payload_fields"]

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_verifies_body_codec_at_descriptor_seam(self, case):
        descriptor = descriptor_for_model(case["model"])
        payload = case["payload"]

        body = descriptor.encode_body(payload)

        assert body.hex() == case["body_hex"]
        assert descriptor.decode_body(payload.package_id, payload.channel_id, payload.instance_id, body) == payload

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_round_trips_through_public_codec(self, case):
        payload = case["payload"]

        decoded = decode_payload(encode_payload(payload))

        assert decoded.payload == payload
        assert decoded.wire_checksum.valid
        assert decoded.diagnostics == ()
        assert decoded.response_result == getattr(payload, "response_result", None)

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_encodes_through_cli(self, case):
        encoded = _encode_cli_payload(case)

        assert encoded.returncode == 0, encoded.stderr
        assert encoded.stdout.strip() == encode_payload(case["payload"]).hex()

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_verifies_cli_json_decode_output(self, case):
        encoded_hex = encode_payload(case["payload"]).hex()

        decoded = _run_cli("decode", "--hex", encoded_hex, "--json")

        assert decoded.returncode == 0, decoded.stderr
        decoded_json = json.loads(decoded.stdout)
        for key, value in case["json_fields"].items():
            assert decoded_json[key] == value
        assert decoded_json["wire_checksum"]["valid"] is True

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_verifies_human_decode_output(self, case):
        encoded_hex = encode_payload(case["payload"]).hex()

        decoded = _run_cli("decode", "--hex", encoded_hex)

        assert decoded.returncode == 0, decoded.stderr
        for line in case["human_lines"]:
            assert line in decoded.stdout

    @pytest.mark.parametrize("case", BODY_VALIDATION_CONTRACT_CASES, ids=_validation_id)
    def test_ordinary_modeled_payload_contract_localizes_strict_and_lenient_body_validation(self, case):
        descriptor = descriptor_for_model(case["model"])

        with pytest.raises(ValidationError):
            descriptor.decode_body(PackageId(1), ChannelId(2), InstanceId(42), case["body"])

        diagnostics = []
        decoded = descriptor.decode_body(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            case["body"],
            strict=False,
            diagnostics=diagnostics,
        )

        assert decoded == case["decoded_payload"]
        assert diagnostics == case["diagnostics"]
