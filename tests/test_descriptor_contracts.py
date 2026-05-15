import json
import subprocess
import sys

import pytest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptor_for_model
from ncsi_codec.models import GetPackageStatusResponse


ORDINARY_MODELED_PAYLOAD_CASES = (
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
            ("response_code", 2, False),
            ("reason_code", 2, False),
            ("hardware_arbitration_status", 4, False),
        ),
        "encode_parameters": ("--hardware-arbitration-status",),
        "payload_fields": (("hardware_arbitration_status", 4, "hex"),),
        "body_hex": "0000000011223344",
        "human_lines": (
            "Control Response: Get Package Status",
            "Response Code: 0",
            "Reason Code: 0",
            "Hardware Arbitration Status: 0x11223344",
        ),
    },
)


def _contract_id(case):
    return "%s %s" % (case["name"], case["body_shape_name"])


def _run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "ncsi_codec", *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


class DescriptorContractTests:
    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_names_payload_and_body_shape(self, case):
        descriptor = descriptor_for_model(case["model"])

        assert descriptor.name == case["name"]
        assert descriptor.kind == case["kind"]
        assert descriptor.cli_name == case["cli_name"]
        assert tuple((field.name, field.width, field.reserved) for field in descriptor.body_fields) == \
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

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_verifies_cli_json_decode_output(self, case):
        encoded_hex = encode_payload(case["payload"]).hex()

        decoded = _run_cli("decode", "--hex", encoded_hex, "--json")

        assert decoded.returncode == 0, decoded.stderr
        decoded_json = json.loads(decoded.stdout)
        assert decoded_json["kind"] == "control_response"
        assert decoded_json["name"] == case["name"]
        assert decoded_json["response_result"] == {"code": 0, "reason": 0}
        assert decoded_json["hardware_arbitration_status"] == 0x11223344
        assert decoded_json["wire_checksum"]["valid"] is True

    @pytest.mark.parametrize("case", ORDINARY_MODELED_PAYLOAD_CASES, ids=_contract_id)
    def test_ordinary_modeled_payload_contract_verifies_human_decode_output(self, case):
        encoded_hex = encode_payload(case["payload"]).hex()

        decoded = _run_cli("decode", "--hex", encoded_hex)

        assert decoded.returncode == 0, decoded.stderr
        for line in case["human_lines"]:
            assert line in decoded.stdout
