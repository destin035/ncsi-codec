import pytest

from ncsi_codec import ChannelId, InstanceId, PackageId, ValidationError, decode_payload, encode_payload
from ncsi_codec._payload_descriptors import descriptors, descriptor_for_model, non_ordinary_payload_boundaries
from ncsi_codec.models import (
    GetParametersResponse,
    IanaEnterpriseNumber,
    OemControlCommand,
    OemControlResponse,
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestResponse,
    ResponseResult,
    SendNcPldmReplyCommand,
    SendNcPldmReplyResponse,
)


NON_ORDINARY_PAYLOAD_BOUNDARIES = (
    {
        "model": OemControlCommand,
        "name": "OEM",
        "boundary_reason": "OEM Extension bodies require an OEM Envelope and preserved Raw Body",
    },
    {
        "model": PldmRequestOverNcsiOverRbtCommand,
        "name": "PLDM Request over NC-SI over RBT",
        "boundary_reason": "Opaque Standard Body bytes are preserved without nested protocol parsing",
    },
    {
        "model": GetParametersResponse,
        "name": "Get Parameters",
        "boundary_reason": "multi-list response bodies require cross-list count validation",
    },
    {
        "model": SendNcPldmReplyResponse,
        "name": "Send NC PLDM Reply",
        "boundary_reason": "bit-level reserved flag rules cannot be expressed as byte-width fields",
    },
)


def _boundary_id(case):
    return "%s - %s" % (case["name"], case["boundary_reason"])


class NonOrdinaryPayloadBoundaryTests:
    def test_remaining_custom_descriptor_implementations_are_listed_by_boundary(self):
        listed = {
            (boundary.category, boundary.model, boundary.reason)
            for boundary in non_ordinary_payload_boundaries()
        }

        assert listed == {
            (
                "OEM Extension",
                OemControlCommand,
                "OEM Extension bodies require an OEM Envelope and preserved Raw Body",
            ),
            (
                "OEM Extension",
                OemControlResponse,
                "OEM Extension bodies require an OEM Envelope and preserved Raw Body",
            ),
            (
                "Opaque Standard Body",
                PldmRequestOverNcsiOverRbtCommand,
                "Opaque Standard Body bytes are preserved without nested protocol parsing",
            ),
            (
                "Opaque Standard Body",
                PldmRequestOverNcsiOverRbtResponse,
                "Opaque Standard Body bytes are preserved without nested protocol parsing",
            ),
            (
                "Opaque Standard Body",
                QueryPendingNcPldmRequestResponse,
                "Opaque Standard Body bytes are preserved without nested protocol parsing",
            ),
            (
                "Opaque Standard Body",
                SendNcPldmReplyCommand,
                "Opaque Standard Body bytes are preserved without nested protocol parsing",
            ),
            (
                "multi-list response body",
                GetParametersResponse,
                "multi-list response bodies require cross-list count validation",
            ),
            (
                "bit-level reserved rule",
                SendNcPldmReplyResponse,
                "bit-level reserved flag rules cannot be expressed as byte-width fields",
            ),
        }

    def test_listed_custom_descriptor_implementations_stay_outside_payload_field_path(self):
        listed_models = {boundary.model for boundary in non_ordinary_payload_boundaries()}
        observed_custom_models = {
            descriptor.model
            for descriptor in descriptors()
            if descriptor.model in listed_models and not descriptor.payload_fields
        }

        assert observed_custom_models == listed_models

    def test_oem_extension_keeps_envelope_and_raw_body_custom(self):
        case = NON_ORDINARY_PAYLOAD_BOUNDARIES[0]
        descriptor = descriptor_for_model(case["model"])
        command = OemControlCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            iana_enterprise_number=IanaEnterpriseNumber(0x112233),
            raw_body=b"\xde\xad\xbe\xef",
        )

        encoded = encode_payload(command)
        decoded = decode_payload(encoded)

        assert _boundary_id(case) == \
            "OEM - OEM Extension bodies require an OEM Envelope and preserved Raw Body"
        assert descriptor.payload_fields == ()
        assert descriptor.to_json(command)["body_kind"] == "oem_envelope"
        assert descriptor.encode_body(command).hex() == "00112233deadbeef"
        assert decoded.payload == command
        assert decoded.payload.raw_body == b"\xde\xad\xbe\xef"

    def test_opaque_standard_body_preserves_nested_protocol_bytes(self):
        case = NON_ORDINARY_PAYLOAD_BOUNDARIES[1]
        descriptor = descriptor_for_model(case["model"])
        command = PldmRequestOverNcsiOverRbtCommand(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            opaque_body=bytes.fromhex("80010203deadbe"),
        )

        decoded = decode_payload(encode_payload(command))

        assert _boundary_id(case) == \
            "PLDM Request over NC-SI over RBT - Opaque Standard Body bytes are preserved without nested protocol parsing"
        assert descriptor.payload_fields == ()
        assert descriptor.to_json(command)["body_kind"] == "opaque_standard_body"
        assert descriptor.to_json(command)["opaque_body_hex"] == "80010203deadbe"
        assert decoded.payload == command
        assert decoded.payload.opaque_body == bytes.fromhex("80010203deadbe")

    def test_get_parameters_multi_list_response_keeps_custom_count_validation(self):
        case = NON_ORDINARY_PAYLOAD_BOUNDARIES[2]
        descriptor = descriptor_for_model(case["model"])
        malformed_body = bytes.fromhex(
            "00000000020000a5010000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f1234"
        )

        with pytest.raises(ValidationError):
            descriptor.decode_body(PackageId(1), ChannelId(2), InstanceId(42), malformed_body)

        diagnostics = []
        decoded = descriptor.decode_body(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            malformed_body,
            strict=False,
            diagnostics=diagnostics,
        )

        assert _boundary_id(case) == \
            "Get Parameters - multi-list response bodies require cross-list count validation"
        assert descriptor.payload_fields == ()
        assert diagnostics == ["list count fields do not match body length"]
        assert decoded.mac_address_count == 1
        assert decoded.vlan_tag_count == 0
        assert decoded.mac_addresses == (b"\x0a\x0b\x0c\x0d\x0e\x0f",)
        assert decoded.vlan_tags == ()

    def test_bit_level_reserved_rule_stays_custom_for_send_nc_pldm_reply_response(self):
        case = NON_ORDINARY_PAYLOAD_BOUNDARIES[3]
        descriptor = descriptor_for_model(case["model"])
        malformed_body = b"\x00\x00\x00\x00\x00\x00\x00\x81"
        expected = SendNcPldmReplyResponse(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            response_result=ResponseResult(code=0, reason=0),
            pending_request=1,
        )

        with pytest.raises(ValidationError):
            descriptor.decode_body(PackageId(1), ChannelId(2), InstanceId(42), malformed_body)

        diagnostics = []
        decoded = descriptor.decode_body(
            PackageId(1),
            ChannelId(2),
            InstanceId(42),
            malformed_body,
            strict=False,
            diagnostics=diagnostics,
        )

        assert _boundary_id(case) == \
            "Send NC PLDM Reply - bit-level reserved flag rules cannot be expressed as byte-width fields"
        assert descriptor.payload_fields == ()
        assert decoded == expected
        assert diagnostics == ["reserved response fields"]
