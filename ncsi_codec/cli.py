import argparse
import json
import sys

from .codec import decode_payload, encode_payload
from .ethernet import unwrap_ethernet_frame, wrap_ethernet_frame
from .errors import NcsiCodecError
from .models import (
    AenEnableCommand,
    AenEnableResponse,
    AenModeFlags,
    ChannelId,
    ClearInitialStateCommand,
    ClearInitialStateResponse,
    ConfigurationRequiredAen,
    DeselectPackageCommand,
    DeselectPackageResponse,
    DisableChannelCommand,
    DisableBroadcastFilteringCommand,
    DisableBroadcastFilteringResponse,
    DisableChannelNetworkTxCommand,
    DisableChannelNetworkTxResponse,
    DisableGlobalMulticastFilteringCommand,
    DisableGlobalMulticastFilteringResponse,
    DisableChannelResponse,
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
    InstanceId,
    OemControlCommand,
    OemControlResponse,
    PackageId,
    PldmRequestOverNcsiOverRbtCommand,
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestCommand,
    QueryPendingNcPldmRequestResponse,
    RawPayload,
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
    _add_identifiers(encode_commands.add_parser("clear-initial-state"))
    _add_simple_response_parser(encode_commands, "clear-initial-state-response")

    select_package = encode_commands.add_parser("select-package")
    _add_identifiers(select_package)
    select_package.add_argument("--hardware-arbitration", type=_parse_int, required=True)
    _add_simple_response_parser(encode_commands, "select-package-response")

    _add_identifiers(encode_commands.add_parser("deselect-package"))
    _add_simple_response_parser(encode_commands, "deselect-package-response")
    _add_identifiers(encode_commands.add_parser("enable-channel"))
    _add_simple_response_parser(encode_commands, "enable-channel-response")

    disable_channel = encode_commands.add_parser("disable-channel")
    _add_identifiers(disable_channel)
    disable_channel.add_argument("--allow-link-down", type=_parse_int, required=True)
    _add_simple_response_parser(encode_commands, "disable-channel-response")

    _add_identifiers(encode_commands.add_parser("reset-channel"))
    _add_simple_response_parser(encode_commands, "reset-channel-response")

    _add_identifiers(encode_commands.add_parser("enable-channel-network-tx"))
    _add_simple_response_parser(encode_commands, "enable-channel-network-tx-response")
    _add_identifiers(encode_commands.add_parser("disable-channel-network-tx"))
    _add_simple_response_parser(encode_commands, "disable-channel-network-tx-response")

    aen_enable = encode_commands.add_parser("aen-enable")
    _add_identifiers(aen_enable)
    aen_enable.add_argument("--mc-id", type=_parse_int, required=True)
    aen_enable.add_argument("--mode", type=_parse_int, required=True)
    _add_simple_response_parser(encode_commands, "aen-enable-response")

    set_link = encode_commands.add_parser("set-link")
    _add_identifiers(set_link)
    set_link.add_argument("--link-mode", type=_parse_int, required=True)
    set_link.add_argument("--oem-link-mode", type=_parse_int, required=True)
    _add_simple_response_parser(encode_commands, "set-link-response")

    _add_identifiers(encode_commands.add_parser("get-link-status"))
    get_link_status_response = encode_commands.add_parser("get-link-status-response")
    _add_identifiers(get_link_status_response)
    get_link_status_response.add_argument("--response-code", type=_parse_int, required=True)
    get_link_status_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_link_status_response.add_argument("--link-status", type=_parse_int, required=True)
    get_link_status_response.add_argument("--other-indications", type=_parse_int, required=True)
    get_link_status_response.add_argument("--oem-link-status", type=_parse_int, required=True)

    set_vlan_filter = encode_commands.add_parser("set-vlan-filter")
    _add_identifiers(set_vlan_filter)
    set_vlan_filter.add_argument("--vlan-id", type=_parse_int, required=True)
    set_vlan_filter.add_argument("--filter-index", type=_parse_int, required=True)
    set_vlan_filter.add_argument("--enable", type=_parse_int, required=True)

    enable_vlan = encode_commands.add_parser("enable-vlan")
    _add_identifiers(enable_vlan)
    enable_vlan.add_argument("--mode", type=_parse_int, required=True)

    _add_identifiers(encode_commands.add_parser("disable-vlan"))

    set_vlan_filter_response = encode_commands.add_parser("set-vlan-filter-response")
    _add_identifiers(set_vlan_filter_response)
    set_vlan_filter_response.add_argument("--response-code", type=_parse_int, required=True)
    set_vlan_filter_response.add_argument("--reason-code", type=_parse_int, required=True)

    enable_vlan_response = encode_commands.add_parser("enable-vlan-response")
    _add_identifiers(enable_vlan_response)
    enable_vlan_response.add_argument("--response-code", type=_parse_int, required=True)
    enable_vlan_response.add_argument("--reason-code", type=_parse_int, required=True)

    disable_vlan_response = encode_commands.add_parser("disable-vlan-response")
    _add_identifiers(disable_vlan_response)
    disable_vlan_response.add_argument("--response-code", type=_parse_int, required=True)
    disable_vlan_response.add_argument("--reason-code", type=_parse_int, required=True)

    set_mac_address = encode_commands.add_parser("set-mac-address")
    _add_identifiers(set_mac_address)
    set_mac_address.add_argument("--mac-address", required=True)
    set_mac_address.add_argument("--mac-address-index", type=_parse_int, required=True)
    set_mac_address.add_argument("--address-type-and-operation", type=_parse_int, required=True)

    enable_broadcast_filtering = encode_commands.add_parser("enable-broadcast-filtering")
    _add_identifiers(enable_broadcast_filtering)
    enable_broadcast_filtering.add_argument("--mode", type=_parse_int, required=True)

    _add_identifiers(encode_commands.add_parser("disable-broadcast-filtering"))

    enable_global_multicast_filtering = encode_commands.add_parser("enable-global-multicast-filtering")
    _add_identifiers(enable_global_multicast_filtering)
    enable_global_multicast_filtering.add_argument("--mode", type=_parse_int, required=True)

    _add_identifiers(encode_commands.add_parser("disable-global-multicast-filtering"))

    set_mac_address_response = encode_commands.add_parser("set-mac-address-response")
    _add_identifiers(set_mac_address_response)
    set_mac_address_response.add_argument("--response-code", type=_parse_int, required=True)
    set_mac_address_response.add_argument("--reason-code", type=_parse_int, required=True)

    enable_broadcast_filtering_response = encode_commands.add_parser("enable-broadcast-filtering-response")
    _add_identifiers(enable_broadcast_filtering_response)
    enable_broadcast_filtering_response.add_argument("--response-code", type=_parse_int, required=True)
    enable_broadcast_filtering_response.add_argument("--reason-code", type=_parse_int, required=True)

    disable_broadcast_filtering_response = encode_commands.add_parser("disable-broadcast-filtering-response")
    _add_identifiers(disable_broadcast_filtering_response)
    disable_broadcast_filtering_response.add_argument("--response-code", type=_parse_int, required=True)
    disable_broadcast_filtering_response.add_argument("--reason-code", type=_parse_int, required=True)

    enable_global_multicast_filtering_response = encode_commands.add_parser("enable-global-multicast-filtering-response")
    _add_identifiers(enable_global_multicast_filtering_response)
    enable_global_multicast_filtering_response.add_argument("--response-code", type=_parse_int, required=True)
    enable_global_multicast_filtering_response.add_argument("--reason-code", type=_parse_int, required=True)

    disable_global_multicast_filtering_response = encode_commands.add_parser("disable-global-multicast-filtering-response")
    _add_identifiers(disable_global_multicast_filtering_response)
    disable_global_multicast_filtering_response.add_argument("--response-code", type=_parse_int, required=True)
    disable_global_multicast_filtering_response.add_argument("--reason-code", type=_parse_int, required=True)

    set_ncsi_flow_control = encode_commands.add_parser("set-ncsi-flow-control")
    _add_identifiers(set_ncsi_flow_control)
    set_ncsi_flow_control.add_argument("--mode", type=_parse_int, required=True)

    set_ncsi_flow_control_response = encode_commands.add_parser("set-ncsi-flow-control-response")
    _add_identifiers(set_ncsi_flow_control_response)
    set_ncsi_flow_control_response.add_argument("--response-code", type=_parse_int, required=True)
    set_ncsi_flow_control_response.add_argument("--reason-code", type=_parse_int, required=True)

    get_version_id = encode_commands.add_parser("get-version-id")
    _add_identifiers(get_version_id)

    get_version_id_response = encode_commands.add_parser("get-version-id-response")
    _add_identifiers(get_version_id_response)
    get_version_id_response.add_argument("--response-code", type=_parse_int, required=True)
    get_version_id_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_version_id_response.add_argument("--major", type=_parse_int, required=True)
    get_version_id_response.add_argument("--minor", type=_parse_int, required=True)
    get_version_id_response.add_argument("--update", type=_parse_int, required=True)
    get_version_id_response.add_argument("--alpha1", type=_parse_int, required=True)
    get_version_id_response.add_argument("--alpha2", type=_parse_int, required=True)
    get_version_id_response.add_argument("--firmware-name-hex", required=True)
    get_version_id_response.add_argument("--firmware-version", type=_parse_int, required=True)
    get_version_id_response.add_argument("--pci-vendor-id", type=_parse_int, required=True)
    get_version_id_response.add_argument("--pci-device-id", type=_parse_int, required=True)
    get_version_id_response.add_argument("--pci-subsystem-vendor-id", type=_parse_int, required=True)
    get_version_id_response.add_argument("--pci-subsystem-id", type=_parse_int, required=True)
    get_version_id_response.add_argument("--manufacturer-id", type=_parse_int, required=True)

    get_capabilities = encode_commands.add_parser("get-capabilities")
    _add_identifiers(get_capabilities)

    get_capabilities_response = encode_commands.add_parser("get-capabilities-response")
    _add_identifiers(get_capabilities_response)
    get_capabilities_response.add_argument("--response-code", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--capabilities", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--broadcast-filter-capabilities", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--multicast-filter-capabilities", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--buffering-capabilities", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--aen-control-support", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--vlan-filter-count", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--mixed-filter-count", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--multicast-filter-count", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--unicast-filter-count", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--vlan-mode", type=_parse_int, required=True)
    get_capabilities_response.add_argument("--channel-count", type=_parse_int, required=True)

    get_parameters = encode_commands.add_parser("get-parameters")
    _add_identifiers(get_parameters)

    get_parameters_response = encode_commands.add_parser("get-parameters-response")
    _add_identifiers(get_parameters_response)
    get_parameters_response.add_argument("--response-code", type=_parse_int, required=True)
    get_parameters_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_parameters_response.add_argument("--mac-address-count", type=_parse_int, required=True)
    get_parameters_response.add_argument("--mac-address-enable-flags", type=_parse_int, required=True)
    get_parameters_response.add_argument("--vlan-tag-count", type=_parse_int, required=True)
    get_parameters_response.add_argument("--vlan-tag-enable-flags", type=_parse_int, required=True)
    get_parameters_response.add_argument("--link-mode", type=_parse_int, required=True)
    get_parameters_response.add_argument("--broadcast-filter-mode", type=_parse_int, required=True)
    get_parameters_response.add_argument("--valid-modes", type=_parse_int, required=True)
    get_parameters_response.add_argument("--vlan-mode", type=_parse_int, required=True)
    get_parameters_response.add_argument("--flow-control-mode", type=_parse_int, required=True)
    get_parameters_response.add_argument("--aen-control-mode", type=_parse_int, required=True)
    get_parameters_response.add_argument("--mac-address", action="append", default=[])
    get_parameters_response.add_argument("--vlan-tag", type=_parse_int, action="append", default=[])

    _add_identifiers(encode_commands.add_parser("get-controller-packet-statistics"))
    get_controller_packet_statistics_response = encode_commands.add_parser(
        "get-controller-packet-statistics-response"
    )
    _add_identifiers(get_controller_packet_statistics_response)
    get_controller_packet_statistics_response.add_argument("--response-code", type=_parse_int, required=True)
    get_controller_packet_statistics_response.add_argument("--reason-code", type=_parse_int, required=True)
    _add_counter_arguments(get_controller_packet_statistics_response, _CONTROLLER_STATISTICS_FIELDS)
    _add_identifiers(encode_commands.add_parser("get-ncsi-statistics"))
    get_ncsi_statistics_response = encode_commands.add_parser("get-ncsi-statistics-response")
    _add_identifiers(get_ncsi_statistics_response)
    get_ncsi_statistics_response.add_argument("--response-code", type=_parse_int, required=True)
    get_ncsi_statistics_response.add_argument("--reason-code", type=_parse_int, required=True)
    _add_counter_arguments(get_ncsi_statistics_response, _NCSI_STATISTICS_FIELDS)
    _add_identifiers(encode_commands.add_parser("get-ncsi-pass-through-statistics"))
    _add_identifiers(encode_commands.add_parser("get-package-status"))
    _add_identifiers(encode_commands.add_parser("get-package-uuid"))
    _add_identifiers(encode_commands.add_parser("get-mc-mac-address"))

    get_ncsi_pass_through_statistics_response = encode_commands.add_parser(
        "get-ncsi-pass-through-statistics-response"
    )
    _add_identifiers(get_ncsi_pass_through_statistics_response)
    get_ncsi_pass_through_statistics_response.add_argument("--response-code", type=_parse_int, required=True)
    get_ncsi_pass_through_statistics_response.add_argument("--reason-code", type=_parse_int, required=True)
    _add_counter_arguments(get_ncsi_pass_through_statistics_response, _NCSI_PASS_THROUGH_STATISTICS_FIELDS)

    get_package_status_response = encode_commands.add_parser("get-package-status-response")
    _add_identifiers(get_package_status_response)
    get_package_status_response.add_argument("--response-code", type=_parse_int, required=True)
    get_package_status_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_package_status_response.add_argument("--hardware-arbitration-status", type=_parse_int, required=True)

    get_package_uuid_response = encode_commands.add_parser("get-package-uuid-response")
    _add_identifiers(get_package_uuid_response)
    get_package_uuid_response.add_argument("--response-code", type=_parse_int, required=True)
    get_package_uuid_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_package_uuid_response.add_argument("--uuid", required=True)

    get_mc_mac_address_response = encode_commands.add_parser("get-mc-mac-address-response")
    _add_identifiers(get_mc_mac_address_response)
    get_mc_mac_address_response.add_argument("--response-code", type=_parse_int, required=True)
    get_mc_mac_address_response.add_argument("--reason-code", type=_parse_int, required=True)
    get_mc_mac_address_response.add_argument("--address-count", type=_parse_int, required=True)
    get_mc_mac_address_response.add_argument("--mac-address", action="append", default=[])

    pldm_request = encode_commands.add_parser("pldm-request-over-ncsi-over-rbt")
    _add_identifiers(pldm_request)
    pldm_request.add_argument("--opaque-body", required=True)

    pldm_request_response = encode_commands.add_parser("pldm-request-over-ncsi-over-rbt-response")
    _add_identifiers(pldm_request_response)
    pldm_request_response.add_argument("--response-code", type=_parse_int, required=True)
    pldm_request_response.add_argument("--reason-code", type=_parse_int, required=True)
    pldm_request_response.add_argument("--opaque-body", required=True)

    _add_identifiers(encode_commands.add_parser("query-pending-nc-pldm-request"))

    query_pending_nc_pldm_request_response = encode_commands.add_parser(
        "query-pending-nc-pldm-request-response"
    )
    _add_identifiers(query_pending_nc_pldm_request_response)
    query_pending_nc_pldm_request_response.add_argument("--response-code", type=_parse_int, required=True)
    query_pending_nc_pldm_request_response.add_argument("--reason-code", type=_parse_int, required=True)
    query_pending_nc_pldm_request_response.add_argument("--opaque-body", required=True)

    send_nc_pldm_reply = encode_commands.add_parser("send-nc-pldm-reply")
    _add_identifiers(send_nc_pldm_reply)
    send_nc_pldm_reply.add_argument("--opaque-body", required=True)

    send_nc_pldm_reply_response = encode_commands.add_parser("send-nc-pldm-reply-response")
    _add_identifiers(send_nc_pldm_reply_response)
    send_nc_pldm_reply_response.add_argument("--response-code", type=_parse_int, required=True)
    send_nc_pldm_reply_response.add_argument("--reason-code", type=_parse_int, required=True)
    send_nc_pldm_reply_response.add_argument("--pending-request", type=_parse_int, required=True)

    link_status_change_aen = encode_commands.add_parser("link-status-change-aen")
    _add_identifiers(link_status_change_aen)
    link_status_change_aen.add_argument("--link-status", type=_parse_int, required=True)
    link_status_change_aen.add_argument("--oem-link-status", type=_parse_int, required=True)
    _add_identifiers(encode_commands.add_parser("configuration-required-aen"))
    host_driver_status_change_aen = encode_commands.add_parser("host-driver-status-change-aen")
    _add_identifiers(host_driver_status_change_aen)
    host_driver_status_change_aen.add_argument("--host-driver-status", type=_parse_int, required=True)

    oem_command = encode_commands.add_parser("oem-command")
    _add_identifiers(oem_command)
    oem_command.add_argument("--iana-enterprise-number", type=_parse_int, required=True)
    oem_command.add_argument("--body", required=True)

    oem_response = encode_commands.add_parser("oem-response")
    _add_identifiers(oem_response)
    oem_response.add_argument("--response-code", type=_parse_int, required=True)
    oem_response.add_argument("--reason-code", type=_parse_int, required=True)
    oem_response.add_argument("--iana-enterprise-number", type=_parse_int, required=True)
    oem_response.add_argument("--body", required=True)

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


def _add_simple_response_parser(commands, name):
    response = commands.add_parser(name)
    _add_identifiers(response)
    response.add_argument("--response-code", type=_parse_int, required=True)
    response.add_argument("--reason-code", type=_parse_int, required=True)


def _add_counter_arguments(command, fields):
    for field, _label in fields:
        command.add_argument("--" + field.replace("_", "-"), type=_parse_int, required=True)


def _run_encode(args):
    if args.command == "clear-initial-state":
        payload = ClearInitialStateCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "select-package":
        payload = SelectPackageCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            hardware_arbitration=args.hardware_arbitration,
        )
    elif args.command == "deselect-package":
        payload = DeselectPackageCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "enable-channel":
        payload = EnableChannelCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "disable-channel":
        payload = DisableChannelCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            allow_link_down=args.allow_link_down,
        )
    elif args.command == "reset-channel":
        payload = ResetChannelCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command in _SIMPLE_RESPONSE_COMMANDS:
        payload = _SIMPLE_RESPONSE_COMMANDS[args.command](
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "enable-channel-network-tx":
        payload = EnableChannelNetworkTxCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "disable-channel-network-tx":
        payload = DisableChannelNetworkTxCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "aen-enable":
        payload = AenEnableCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mc_id=args.mc_id,
            mode=AenModeFlags(args.mode),
        )
    elif args.command == "set-link":
        payload = SetLinkCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            link_mode=args.link_mode,
            oem_link_mode=args.oem_link_mode,
        )
    elif args.command == "get-link-status":
        payload = GetLinkStatusCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-link-status-response":
        payload = GetLinkStatusResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            link_status=LinkStatusFlags(args.link_status),
            other_indications=args.other_indications,
            oem_link_status=args.oem_link_status,
        )
    elif args.command == "set-vlan-filter":
        payload = SetVlanFilterCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            vlan_id=args.vlan_id,
            filter_index=args.filter_index,
            enable=args.enable,
        )
    elif args.command == "enable-vlan":
        payload = EnableVlanCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mode=args.mode,
        )
    elif args.command == "disable-vlan":
        payload = DisableVlanCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "set-vlan-filter-response":
        payload = SetVlanFilterResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "enable-vlan-response":
        payload = EnableVlanResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "disable-vlan-response":
        payload = DisableVlanResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "set-mac-address":
        payload = SetMacAddressCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mac_address=_parse_mac_address(args.mac_address),
            mac_address_index=args.mac_address_index,
            address_type_and_operation=args.address_type_and_operation,
        )
    elif args.command == "enable-broadcast-filtering":
        payload = EnableBroadcastFilteringCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mode=args.mode,
        )
    elif args.command == "disable-broadcast-filtering":
        payload = DisableBroadcastFilteringCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "enable-global-multicast-filtering":
        payload = EnableGlobalMulticastFilteringCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mode=args.mode,
        )
    elif args.command == "disable-global-multicast-filtering":
        payload = DisableGlobalMulticastFilteringCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "set-mac-address-response":
        payload = SetMacAddressResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "enable-broadcast-filtering-response":
        payload = EnableBroadcastFilteringResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "disable-broadcast-filtering-response":
        payload = DisableBroadcastFilteringResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "enable-global-multicast-filtering-response":
        payload = EnableGlobalMulticastFilteringResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "disable-global-multicast-filtering-response":
        payload = DisableGlobalMulticastFilteringResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "set-ncsi-flow-control":
        payload = SetNcsiFlowControlCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            mode=args.mode,
        )
    elif args.command == "set-ncsi-flow-control-response":
        payload = SetNcsiFlowControlResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
        )
    elif args.command == "get-version-id":
        payload = GetVersionIdCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-version-id-response":
        payload = GetVersionIdResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            major=args.major,
            minor=args.minor,
            update=args.update,
            alpha1=args.alpha1,
            alpha2=args.alpha2,
            firmware_name=_parse_hex(args.firmware_name_hex),
            firmware_version=args.firmware_version,
            pci_vendor_id=args.pci_vendor_id,
            pci_device_id=args.pci_device_id,
            pci_subsystem_vendor_id=args.pci_subsystem_vendor_id,
            pci_subsystem_id=args.pci_subsystem_id,
            manufacturer_id=args.manufacturer_id,
        )
    elif args.command == "get-capabilities":
        payload = GetCapabilitiesCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-capabilities-response":
        payload = GetCapabilitiesResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            capabilities=args.capabilities,
            broadcast_filter_capabilities=args.broadcast_filter_capabilities,
            multicast_filter_capabilities=args.multicast_filter_capabilities,
            buffering_capabilities=args.buffering_capabilities,
            aen_control_support=args.aen_control_support,
            vlan_filter_count=args.vlan_filter_count,
            mixed_filter_count=args.mixed_filter_count,
            multicast_filter_count=args.multicast_filter_count,
            unicast_filter_count=args.unicast_filter_count,
            vlan_mode=args.vlan_mode,
            channel_count=args.channel_count,
        )
    elif args.command == "get-parameters":
        payload = GetParametersCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-parameters-response":
        payload = GetParametersResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            mac_address_count=args.mac_address_count,
            mac_address_enable_flags=args.mac_address_enable_flags,
            vlan_tag_count=args.vlan_tag_count,
            vlan_tag_enable_flags=args.vlan_tag_enable_flags,
            link_mode=args.link_mode,
            broadcast_filter_mode=args.broadcast_filter_mode,
            valid_modes=args.valid_modes,
            vlan_mode=args.vlan_mode,
            flow_control_mode=args.flow_control_mode,
            aen_control_mode=args.aen_control_mode,
            mac_addresses=tuple(_parse_mac_address(value) for value in args.mac_address),
            vlan_tags=tuple(args.vlan_tag),
        )
    elif args.command == "get-controller-packet-statistics":
        payload = GetControllerPacketStatisticsCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-controller-packet-statistics-response":
        payload = GetControllerPacketStatisticsResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            **_counter_values(args, _CONTROLLER_STATISTICS_FIELDS),
        )
    elif args.command == "get-ncsi-statistics":
        payload = GetNcsiStatisticsCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-ncsi-statistics-response":
        payload = GetNcsiStatisticsResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            **_counter_values(args, _NCSI_STATISTICS_FIELDS),
        )
    elif args.command == "get-ncsi-pass-through-statistics":
        payload = GetNcsiPassThroughStatisticsCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-ncsi-pass-through-statistics-response":
        payload = GetNcsiPassThroughStatisticsResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            **_counter_values(args, _NCSI_PASS_THROUGH_STATISTICS_FIELDS),
        )
    elif args.command == "get-package-status":
        payload = GetPackageStatusCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-package-status-response":
        payload = GetPackageStatusResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            hardware_arbitration_status=args.hardware_arbitration_status,
        )
    elif args.command == "get-package-uuid":
        payload = GetPackageUuidCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-mc-mac-address":
        payload = GetMcMacAddressCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "get-package-uuid-response":
        payload = GetPackageUuidResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            uuid=_parse_uuid(args.uuid),
        )
    elif args.command == "get-mc-mac-address-response":
        payload = GetMcMacAddressResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            address_count=args.address_count,
            mac_addresses=tuple(_parse_mac_address(value) for value in args.mac_address),
        )
    elif args.command == "pldm-request-over-ncsi-over-rbt":
        payload = PldmRequestOverNcsiOverRbtCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            opaque_body=_parse_hex(args.opaque_body),
        )
    elif args.command == "pldm-request-over-ncsi-over-rbt-response":
        payload = PldmRequestOverNcsiOverRbtResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            opaque_body=_parse_hex(args.opaque_body),
        )
    elif args.command == "query-pending-nc-pldm-request":
        payload = QueryPendingNcPldmRequestCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "query-pending-nc-pldm-request-response":
        payload = QueryPendingNcPldmRequestResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            opaque_body=_parse_hex(args.opaque_body),
        )
    elif args.command == "send-nc-pldm-reply":
        payload = SendNcPldmReplyCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            opaque_body=_parse_hex(args.opaque_body),
        )
    elif args.command == "send-nc-pldm-reply-response":
        payload = SendNcPldmReplyResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            pending_request=args.pending_request,
        )
    elif args.command == "link-status-change-aen":
        payload = LinkStatusChangeAen(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            link_status=LinkStatusFlags(args.link_status),
            oem_link_status=args.oem_link_status,
        )
    elif args.command == "configuration-required-aen":
        payload = ConfigurationRequiredAen(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
        )
    elif args.command == "host-driver-status-change-aen":
        payload = HostNetworkControllerDriverStatusChangeAen(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            host_driver_status=HostDriverStatusFlags(args.host_driver_status),
        )
    elif args.command == "oem-command":
        payload = OemControlCommand(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            iana_enterprise_number=IanaEnterpriseNumber(args.iana_enterprise_number),
            raw_body=_parse_hex(args.body),
        )
    elif args.command == "oem-response":
        payload = OemControlResponse(
            package_id=PackageId(args.package_id),
            channel_id=ChannelId(args.channel_id),
            instance_id=InstanceId(args.instance_id),
            response_result=ResponseResult(args.response_code, args.reason_code),
            iana_enterprise_number=IanaEnterpriseNumber(args.iana_enterprise_number),
            raw_body=_parse_hex(args.body),
        )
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


def _counter_values(args, fields):
    return {field: getattr(args, field) for field, _label in fields}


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


def _parse_uuid(value):
    uuid = _parse_hex(value)
    if len(uuid) != 16:
        raise ValueError("UUID must contain exactly 16 bytes")
    return uuid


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
    if isinstance(payload, GetVersionIdCommand):
        result.update({"kind": "control_command", "name": "Get Version ID"})
    elif isinstance(payload, GetCapabilitiesCommand):
        result.update({"kind": "control_command", "name": "Get Capabilities"})
    elif isinstance(payload, GetParametersCommand):
        result.update({"kind": "control_command", "name": "Get Parameters"})
    elif isinstance(payload, GetControllerPacketStatisticsCommand):
        result.update({"kind": "control_command", "name": "Get Controller Packet Statistics"})
    elif isinstance(payload, GetNcsiStatisticsCommand):
        result.update({"kind": "control_command", "name": "Get NC-SI Statistics"})
    elif isinstance(payload, GetNcsiPassThroughStatisticsCommand):
        result.update({"kind": "control_command", "name": "Get NC-SI Pass-through Statistics"})
    elif isinstance(payload, GetPackageStatusCommand):
        result.update({"kind": "control_command", "name": "Get Package Status"})
    elif isinstance(payload, GetPackageUuidCommand):
        result.update({"kind": "control_command", "name": "Get Package UUID"})
    elif isinstance(payload, GetMcMacAddressCommand):
        result.update({"kind": "control_command", "name": "Get MC MAC Address"})
    elif isinstance(payload, QueryPendingNcPldmRequestCommand):
        result.update({"kind": "control_command", "name": "Query Pending NC PLDM Request"})
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_COMMAND_MODELS):
        result.update(
            {
                "kind": "control_command",
                "name": _OPAQUE_STANDARD_BODY_NAMES[type(payload)],
                "body_kind": "opaque_standard_body",
                "opaque_body_hex": payload.opaque_body.hex(),
            }
        )
    elif isinstance(payload, SetLinkCommand):
        result.update(
            {
                "kind": "control_command",
                "name": "Set Link",
                "link_mode": payload.link_mode,
                "oem_link_mode": payload.oem_link_mode,
            }
        )
    elif isinstance(payload, GetLinkStatusCommand):
        result.update({"kind": "control_command", "name": "Get Link Status"})
    elif isinstance(payload, SetVlanFilterCommand):
        result.update(
            {
                "kind": "control_command",
                "name": "Set VLAN Filter",
                "vlan_id": payload.vlan_id,
                "filter_index": payload.filter_index,
                "enable": payload.enable,
            }
        )
    elif isinstance(payload, EnableVlanCommand):
        result.update({"kind": "control_command", "name": "Enable VLAN", "mode": payload.mode})
    elif isinstance(payload, DisableVlanCommand):
        result.update({"kind": "control_command", "name": "Disable VLAN"})
    elif isinstance(payload, SetMacAddressCommand):
        result.update(
            {
                "kind": "control_command",
                "name": "Set MAC Address",
                "mac_address_hex": payload.mac_address.hex(),
                "mac_address_index": payload.mac_address_index,
                "address_type_and_operation": payload.address_type_and_operation,
            }
        )
    elif isinstance(payload, EnableBroadcastFilteringCommand):
        result.update({"kind": "control_command", "name": "Enable Broadcast Filtering", "mode": payload.mode})
    elif isinstance(payload, DisableBroadcastFilteringCommand):
        result.update({"kind": "control_command", "name": "Disable Broadcast Filtering"})
    elif isinstance(payload, EnableGlobalMulticastFilteringCommand):
        result.update({"kind": "control_command", "name": "Enable Global Multicast Filtering", "mode": payload.mode})
    elif isinstance(payload, DisableGlobalMulticastFilteringCommand):
        result.update({"kind": "control_command", "name": "Disable Global Multicast Filtering"})
    elif isinstance(payload, SetNcsiFlowControlCommand):
        result.update({"kind": "control_command", "name": "Set NC-SI Flow Control", "mode": payload.mode})
    elif isinstance(payload, EnableChannelNetworkTxCommand):
        result.update({"kind": "control_command", "name": "Enable Channel Network TX"})
    elif isinstance(payload, DisableChannelNetworkTxCommand):
        result.update({"kind": "control_command", "name": "Disable Channel Network TX"})
    elif isinstance(payload, AenEnableCommand):
        result.update(
            {
                "kind": "control_command",
                "name": "AEN Enable",
                "mc_id": payload.mc_id,
                "mode": _bitfield_to_json(payload.mode),
            }
        )
    elif isinstance(payload, _LIFECYCLE_COMMAND_MODELS):
        result.update({"kind": "control_command", "name": _LIFECYCLE_NAMES[type(payload)]})
        if isinstance(payload, SelectPackageCommand):
            result["hardware_arbitration"] = payload.hardware_arbitration
        elif isinstance(payload, DisableChannelCommand):
            result["allow_link_down"] = payload.allow_link_down
    elif isinstance(payload, GetVersionIdResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Version ID",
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
        )
    elif isinstance(payload, GetCapabilitiesResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Capabilities",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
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
    elif isinstance(payload, GetParametersResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Parameters",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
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
    elif isinstance(payload, GetLinkStatusResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Link Status",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "link_status": _bitfield_to_json(payload.link_status),
                "other_indications": payload.other_indications,
                "oem_link_status": payload.oem_link_status,
            }
        )
    elif isinstance(payload, _VLAN_RESPONSE_MODELS):
        result.update(
            {
                "kind": "control_response",
                "name": _VLAN_NAMES[type(payload)],
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
            }
        )
    elif isinstance(payload, _MAC_FILTER_RESPONSE_MODELS):
        result.update(
            {
                "kind": "control_response",
                "name": _MAC_FILTER_NAMES[type(payload)],
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
            }
        )
    elif isinstance(payload, SetNcsiFlowControlResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Set NC-SI Flow Control",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
            }
        )
    elif isinstance(payload, GetControllerPacketStatisticsResponse):
        result.update(_statistics_response_to_json(payload, "Get Controller Packet Statistics", _CONTROLLER_STATISTICS_FIELDS))
    elif isinstance(payload, GetNcsiStatisticsResponse):
        result.update(_statistics_response_to_json(payload, "Get NC-SI Statistics", _NCSI_STATISTICS_FIELDS))
    elif isinstance(payload, GetNcsiPassThroughStatisticsResponse):
        result.update(
            _statistics_response_to_json(
                payload,
                "Get NC-SI Pass-through Statistics",
                _NCSI_PASS_THROUGH_STATISTICS_FIELDS,
            )
        )
    elif isinstance(payload, GetPackageStatusResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Package Status",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "hardware_arbitration_status": payload.hardware_arbitration_status,
            }
        )
    elif isinstance(payload, GetPackageUuidResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get Package UUID",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "uuid_hex": payload.uuid.hex(),
            }
        )
    elif isinstance(payload, GetMcMacAddressResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Get MC MAC Address",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "address_count": payload.address_count,
                "mac_addresses_hex": [mac_address.hex() for mac_address in payload.mac_addresses],
            }
        )
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_RESPONSE_MODELS):
        result.update(
            {
                "kind": "control_response",
                "name": _OPAQUE_STANDARD_BODY_NAMES[type(payload)],
                "body_kind": "opaque_standard_body",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "opaque_body_hex": payload.opaque_body.hex(),
            }
        )
    elif isinstance(payload, SendNcPldmReplyResponse):
        result.update(
            {
                "kind": "control_response",
                "name": "Send NC PLDM Reply",
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "pending_request": payload.pending_request,
            }
        )
    elif isinstance(payload, LinkStatusChangeAen):
        result.update(
            {
                "kind": "asynchronous_event_notification",
                "name": "Link Status Change",
                "aen_type": 0,
                "link_status": _bitfield_to_json(payload.link_status),
                "oem_link_status": payload.oem_link_status,
            }
        )
    elif isinstance(payload, ConfigurationRequiredAen):
        result.update(
            {
                "kind": "asynchronous_event_notification",
                "name": "Configuration Required",
                "aen_type": 1,
            }
        )
    elif isinstance(payload, HostNetworkControllerDriverStatusChangeAen):
        result.update(
            {
                "kind": "asynchronous_event_notification",
                "name": "Host Network Controller Driver Status Change",
                "aen_type": 2,
                "host_driver_status": _bitfield_to_json(payload.host_driver_status),
            }
        )
    elif isinstance(payload, OemControlCommand):
        result.update(
            {
                "kind": "oem_control_command",
                "name": "OEM Control Command",
                "packet_type": 0x50,
                "iana_enterprise_number": _iana_enterprise_number_to_json(payload.iana_enterprise_number),
                "raw_body_hex": payload.raw_body.hex(),
            }
        )
    elif isinstance(payload, OemControlResponse):
        result.update(
            {
                "kind": "oem_control_response",
                "name": "OEM Control Response",
                "packet_type": 0xD0,
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
                "iana_enterprise_number": _iana_enterprise_number_to_json(payload.iana_enterprise_number),
                "raw_body_hex": payload.raw_body.hex(),
            }
        )
    elif isinstance(payload, _LINK_SIMPLE_RESPONSE_MODELS):
        result.update(
            {
                "kind": "control_response",
                "name": _LINK_NAMES[type(payload)],
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
            }
        )
    elif isinstance(payload, _LIFECYCLE_RESPONSE_MODELS):
        result.update(
            {
                "kind": "control_response",
                "name": _LIFECYCLE_NAMES[type(payload)],
                "response_result": {
                    "code": payload.response_result.code,
                    "reason": payload.response_result.reason,
                },
            }
        )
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
    if isinstance(payload, GetVersionIdCommand):
        lines.append("Control Command: Get Version ID")
    elif isinstance(payload, GetCapabilitiesCommand):
        lines.append("Control Command: Get Capabilities")
    elif isinstance(payload, GetParametersCommand):
        lines.append("Control Command: Get Parameters")
    elif isinstance(payload, GetControllerPacketStatisticsCommand):
        lines.append("Control Command: Get Controller Packet Statistics")
    elif isinstance(payload, GetNcsiStatisticsCommand):
        lines.append("Control Command: Get NC-SI Statistics")
    elif isinstance(payload, GetNcsiPassThroughStatisticsCommand):
        lines.append("Control Command: Get NC-SI Pass-through Statistics")
    elif isinstance(payload, GetPackageStatusCommand):
        lines.append("Control Command: Get Package Status")
    elif isinstance(payload, GetPackageUuidCommand):
        lines.append("Control Command: Get Package UUID")
    elif isinstance(payload, GetMcMacAddressCommand):
        lines.append("Control Command: Get MC MAC Address")
    elif isinstance(payload, QueryPendingNcPldmRequestCommand):
        lines.append("Control Command: Query Pending NC PLDM Request")
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_COMMAND_MODELS):
        lines.append("Control Command: %s" % _OPAQUE_STANDARD_BODY_NAMES[type(payload)])
    elif isinstance(payload, SetLinkCommand):
        lines.append("Control Command: Set Link")
    elif isinstance(payload, GetLinkStatusCommand):
        lines.append("Control Command: Get Link Status")
    elif isinstance(payload, SetVlanFilterCommand):
        lines.append("Control Command: Set VLAN Filter")
    elif isinstance(payload, EnableVlanCommand):
        lines.append("Control Command: Enable VLAN")
    elif isinstance(payload, DisableVlanCommand):
        lines.append("Control Command: Disable VLAN")
    elif isinstance(payload, SetMacAddressCommand):
        lines.append("Control Command: Set MAC Address")
    elif isinstance(payload, EnableBroadcastFilteringCommand):
        lines.append("Control Command: Enable Broadcast Filtering")
    elif isinstance(payload, DisableBroadcastFilteringCommand):
        lines.append("Control Command: Disable Broadcast Filtering")
    elif isinstance(payload, EnableGlobalMulticastFilteringCommand):
        lines.append("Control Command: Enable Global Multicast Filtering")
    elif isinstance(payload, DisableGlobalMulticastFilteringCommand):
        lines.append("Control Command: Disable Global Multicast Filtering")
    elif isinstance(payload, SetNcsiFlowControlCommand):
        lines.append("Control Command: Set NC-SI Flow Control")
    elif isinstance(payload, EnableChannelNetworkTxCommand):
        lines.append("Control Command: Enable Channel Network TX")
    elif isinstance(payload, DisableChannelNetworkTxCommand):
        lines.append("Control Command: Disable Channel Network TX")
    elif isinstance(payload, AenEnableCommand):
        lines.append("Control Command: AEN Enable")
    elif isinstance(payload, _LIFECYCLE_COMMAND_MODELS):
        lines.append("Control Command: %s" % _LIFECYCLE_NAMES[type(payload)])
    elif isinstance(payload, GetVersionIdResponse):
        lines.append("Control Response: Get Version ID")
    elif isinstance(payload, GetCapabilitiesResponse):
        lines.append("Control Response: Get Capabilities")
    elif isinstance(payload, GetParametersResponse):
        lines.append("Control Response: Get Parameters")
    elif isinstance(payload, GetLinkStatusResponse):
        lines.append("Control Response: Get Link Status")
    elif isinstance(payload, _VLAN_RESPONSE_MODELS):
        lines.append("Control Response: %s" % _VLAN_NAMES[type(payload)])
    elif isinstance(payload, _MAC_FILTER_RESPONSE_MODELS):
        lines.append("Control Response: %s" % _MAC_FILTER_NAMES[type(payload)])
    elif isinstance(payload, SetNcsiFlowControlResponse):
        lines.append("Control Response: Set NC-SI Flow Control")
    elif isinstance(payload, GetControllerPacketStatisticsResponse):
        lines.append("Control Response: Get Controller Packet Statistics")
    elif isinstance(payload, GetNcsiStatisticsResponse):
        lines.append("Control Response: Get NC-SI Statistics")
    elif isinstance(payload, GetNcsiPassThroughStatisticsResponse):
        lines.append("Control Response: Get NC-SI Pass-through Statistics")
    elif isinstance(payload, GetPackageStatusResponse):
        lines.append("Control Response: Get Package Status")
    elif isinstance(payload, GetPackageUuidResponse):
        lines.append("Control Response: Get Package UUID")
    elif isinstance(payload, GetMcMacAddressResponse):
        lines.append("Control Response: Get MC MAC Address")
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_RESPONSE_MODELS):
        lines.append("Control Response: %s" % _OPAQUE_STANDARD_BODY_NAMES[type(payload)])
    elif isinstance(payload, SendNcPldmReplyResponse):
        lines.append("Control Response: Send NC PLDM Reply")
    elif isinstance(payload, LinkStatusChangeAen):
        lines.append("Asynchronous Event Notification: Link Status Change")
    elif isinstance(payload, ConfigurationRequiredAen):
        lines.append("Asynchronous Event Notification: Configuration Required")
    elif isinstance(payload, HostNetworkControllerDriverStatusChangeAen):
        lines.append("Asynchronous Event Notification: Host Network Controller Driver Status Change")
    elif isinstance(payload, OemControlCommand):
        lines.append("OEM Control Command")
    elif isinstance(payload, OemControlResponse):
        lines.append("OEM Control Response")
    elif isinstance(payload, _LINK_SIMPLE_RESPONSE_MODELS):
        lines.append("Control Response: %s" % _LINK_NAMES[type(payload)])
    elif isinstance(payload, _LIFECYCLE_RESPONSE_MODELS):
        lines.append("Control Response: %s" % _LIFECYCLE_NAMES[type(payload)])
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
    if isinstance(payload, GetVersionIdResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Version: %d.%d.%d" % (payload.major, payload.minor, payload.update),
                "Firmware Name: %s" % payload.firmware_name.decode("ascii", "replace"),
                "Firmware Version: 0x%08x" % payload.firmware_version,
                "Manufacturer ID: %d" % payload.manufacturer_id,
            ]
        )
    elif isinstance(payload, SelectPackageCommand):
        lines.append("Hardware Arbitration: %d" % payload.hardware_arbitration)
    elif isinstance(payload, DisableChannelCommand):
        lines.append("Allow Link Down: %d" % payload.allow_link_down)
    elif isinstance(payload, SetLinkCommand):
        lines.extend(
            [
                "Link Mode: 0x%08x" % payload.link_mode,
                "OEM Link Mode: 0x%08x" % payload.oem_link_mode,
            ]
        )
    elif isinstance(payload, SetVlanFilterCommand):
        lines.extend(
            [
                "VLAN ID: 0x%04x" % payload.vlan_id,
                "Filter Index: %d" % payload.filter_index,
                "Enable: %d" % payload.enable,
            ]
        )
    elif isinstance(payload, EnableVlanCommand):
        lines.append("VLAN Mode: %d" % payload.mode)
    elif isinstance(payload, SetMacAddressCommand):
        lines.extend(
            [
                "MAC Address: %s" % payload.mac_address.hex(),
                "MAC Address Index: %d" % payload.mac_address_index,
                "Address Type And Operation: 0x%02x" % payload.address_type_and_operation,
            ]
        )
    elif isinstance(payload, EnableBroadcastFilteringCommand):
        lines.append("Broadcast Filtering Mode: 0x%08x" % payload.mode)
    elif isinstance(payload, EnableGlobalMulticastFilteringCommand):
        lines.append("Global Multicast Filtering Mode: 0x%08x" % payload.mode)
    elif isinstance(payload, SetNcsiFlowControlCommand):
        lines.append("Flow Control Mode: %d" % payload.mode)
    elif isinstance(payload, AenEnableCommand):
        lines.extend(
            [
                "MC ID: %d" % payload.mc_id,
                "AEN Mode: 0x%08x" % payload.mode.raw,
                "Known AEN Mode Flags: %s" % _format_flags(payload.mode.known_flags),
                "Unknown AEN Mode Mask: 0x%08x" % payload.mode.unknown_mask,
            ]
        )
    elif isinstance(payload, GetCapabilitiesResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Capabilities: 0x%08x" % payload.capabilities,
                "Broadcast Filter Capabilities: 0x%08x" % payload.broadcast_filter_capabilities,
                "Multicast Filter Capabilities: 0x%08x" % payload.multicast_filter_capabilities,
                "AEN Control Support: 0x%08x" % payload.aen_control_support,
                "Channel Count: %d" % payload.channel_count,
            ]
        )
    elif isinstance(payload, GetParametersResponse):
        lines.extend(
            [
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
        )
    elif isinstance(payload, GetLinkStatusResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Link Status: 0x%08x" % payload.link_status.raw,
                "Known Link Status Flags: %s" % _format_flags(payload.link_status.known_flags),
                "Unknown Link Status Mask: 0x%08x" % payload.link_status.unknown_mask,
                "Other Indications: 0x%08x" % payload.other_indications,
                "OEM Link Status: 0x%08x" % payload.oem_link_status,
            ]
        )
    elif isinstance(payload, _VLAN_RESPONSE_MODELS):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
    elif isinstance(payload, _MAC_FILTER_RESPONSE_MODELS):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
    elif isinstance(payload, SetNcsiFlowControlResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
    elif isinstance(payload, GetControllerPacketStatisticsResponse):
        lines.extend(_statistics_response_to_human(payload, _CONTROLLER_STATISTICS_FIELDS))
    elif isinstance(payload, GetNcsiStatisticsResponse):
        lines.extend(_statistics_response_to_human(payload, _NCSI_STATISTICS_FIELDS))
    elif isinstance(payload, GetNcsiPassThroughStatisticsResponse):
        lines.extend(_statistics_response_to_human(payload, _NCSI_PASS_THROUGH_STATISTICS_FIELDS))
    elif isinstance(payload, GetPackageStatusResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Hardware Arbitration Status: 0x%08x" % payload.hardware_arbitration_status,
            ]
        )
    elif isinstance(payload, GetPackageUuidResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "UUID: %s" % payload.uuid.hex(),
            ]
        )
    elif isinstance(payload, GetMcMacAddressResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Address Count: %d" % payload.address_count,
                "MAC Addresses: %s" % _format_hex_list(payload.mac_addresses),
            ]
        )
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_COMMAND_MODELS):
        lines.append("Opaque Standard Body: %s" % payload.opaque_body.hex())
    elif isinstance(payload, _OPAQUE_STANDARD_BODY_RESPONSE_MODELS):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Opaque Standard Body: %s" % payload.opaque_body.hex(),
            ]
        )
    elif isinstance(payload, SendNcPldmReplyResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
                "Pending Request: %d" % payload.pending_request,
            ]
        )
    elif isinstance(payload, LinkStatusChangeAen):
        lines.extend(
            [
                "AEN Type: 0",
                "Link Status: 0x%08x" % payload.link_status.raw,
                "Known Link Status Flags: %s" % _format_flags(payload.link_status.known_flags),
                "Unknown Link Status Mask: 0x%08x" % payload.link_status.unknown_mask,
                "OEM Link Status: 0x%08x" % payload.oem_link_status,
            ]
        )
    elif isinstance(payload, ConfigurationRequiredAen):
        lines.append("AEN Type: 1")
    elif isinstance(payload, HostNetworkControllerDriverStatusChangeAen):
        lines.extend(
            [
                "AEN Type: 2",
                "Host Driver Status: 0x%08x" % payload.host_driver_status.raw,
                "Known Host Driver Status Flags: %s" % _format_flags(payload.host_driver_status.known_flags),
                "Unknown Host Driver Status Mask: 0x%08x" % payload.host_driver_status.unknown_mask,
            ]
        )
    elif isinstance(payload, OemControlCommand):
        lines.extend(_oem_payload_to_human(payload))
    elif isinstance(payload, OemControlResponse):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
        lines.extend(_oem_payload_to_human(payload))
    elif isinstance(payload, _LINK_SIMPLE_RESPONSE_MODELS):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
    elif isinstance(payload, _LIFECYCLE_RESPONSE_MODELS):
        lines.extend(
            [
                "Response Code: %d" % payload.response_result.code,
                "Reason Code: %d" % payload.response_result.reason,
            ]
        )
    elif isinstance(payload, RawPayload):
        lines.append("Raw Body: %s" % payload.raw_body.hex())
    if decoded.trailing_bytes:
        lines.append("Trailing Bytes: %s" % decoded.trailing_bytes.hex())
    if decoded.diagnostics:
        lines.append("Diagnostics: %s" % ", ".join(decoded.diagnostics))
    return "\n".join(lines)


def _u32_hex(value):
    return "%08x" % value


def _bitfield_to_json(value):
    return {
        "raw": value.raw,
        "known_flags": list(value.known_flags),
        "unknown_mask": value.unknown_mask,
    }


def _iana_enterprise_number_to_json(value):
    return {"value": value.value, "hex": "0x%06x" % value.value}


def _oem_payload_to_human(payload):
    return [
        "IANA Enterprise Number: %d (0x%06x)" % (
            payload.iana_enterprise_number.value,
            payload.iana_enterprise_number.value,
        ),
        "Raw OEM Body: %s" % payload.raw_body.hex(),
    ]


def _format_flags(flags):
    if flags:
        return ", ".join(flags)
    return "none"


def _format_hex_list(values):
    if values:
        return ", ".join(value.hex() for value in values)
    return "none"


def _format_vlan_tags(values):
    if values:
        return ", ".join("0x%04x" % value for value in values)
    return "none"


def _statistics_response_to_json(payload, name, fields):
    result = {
        "kind": "control_response",
        "name": name,
        "response_result": {
            "code": payload.response_result.code,
            "reason": payload.response_result.reason,
        },
    }
    for field, _label in fields:
        result[field] = getattr(payload, field)
    return result


def _statistics_response_to_human(payload, fields):
    lines = [
        "Response Code: %d" % payload.response_result.code,
        "Reason Code: %d" % payload.response_result.reason,
    ]
    for field, label in fields:
        lines.append("%s: %d" % (label, getattr(payload, field)))
    return lines


_LIFECYCLE_NAMES = {
    ClearInitialStateCommand: "Clear Initial State",
    ClearInitialStateResponse: "Clear Initial State",
    SelectPackageCommand: "Select Package",
    SelectPackageResponse: "Select Package",
    DeselectPackageCommand: "Deselect Package",
    DeselectPackageResponse: "Deselect Package",
    EnableChannelCommand: "Enable Channel",
    EnableChannelResponse: "Enable Channel",
    DisableChannelCommand: "Disable Channel",
    DisableChannelResponse: "Disable Channel",
    ResetChannelCommand: "Reset Channel",
    ResetChannelResponse: "Reset Channel",
}

_LIFECYCLE_COMMAND_MODELS = (
    ClearInitialStateCommand,
    SelectPackageCommand,
    DeselectPackageCommand,
    EnableChannelCommand,
    DisableChannelCommand,
    ResetChannelCommand,
)

_LIFECYCLE_RESPONSE_MODELS = (
    ClearInitialStateResponse,
    SelectPackageResponse,
    DeselectPackageResponse,
    EnableChannelResponse,
    DisableChannelResponse,
    ResetChannelResponse,
)

_SIMPLE_RESPONSE_COMMANDS = {
    "clear-initial-state-response": ClearInitialStateResponse,
    "select-package-response": SelectPackageResponse,
    "deselect-package-response": DeselectPackageResponse,
    "enable-channel-response": EnableChannelResponse,
    "disable-channel-response": DisableChannelResponse,
    "reset-channel-response": ResetChannelResponse,
    "enable-channel-network-tx-response": EnableChannelNetworkTxResponse,
    "disable-channel-network-tx-response": DisableChannelNetworkTxResponse,
    "aen-enable-response": AenEnableResponse,
    "set-link-response": SetLinkResponse,
}

_LINK_NAMES = {
    SetLinkResponse: "Set Link",
    EnableChannelNetworkTxResponse: "Enable Channel Network TX",
    DisableChannelNetworkTxResponse: "Disable Channel Network TX",
    AenEnableResponse: "AEN Enable",
}

_LINK_SIMPLE_RESPONSE_MODELS = (
    SetLinkResponse,
    EnableChannelNetworkTxResponse,
    DisableChannelNetworkTxResponse,
    AenEnableResponse,
)

_VLAN_NAMES = {
    SetVlanFilterResponse: "Set VLAN Filter",
    EnableVlanResponse: "Enable VLAN",
    DisableVlanResponse: "Disable VLAN",
}

_VLAN_RESPONSE_MODELS = (
    SetVlanFilterResponse,
    EnableVlanResponse,
    DisableVlanResponse,
)

_MAC_FILTER_NAMES = {
    SetMacAddressResponse: "Set MAC Address",
    EnableBroadcastFilteringResponse: "Enable Broadcast Filtering",
    DisableBroadcastFilteringResponse: "Disable Broadcast Filtering",
    EnableGlobalMulticastFilteringResponse: "Enable Global Multicast Filtering",
    DisableGlobalMulticastFilteringResponse: "Disable Global Multicast Filtering",
}

_MAC_FILTER_RESPONSE_MODELS = (
    SetMacAddressResponse,
    EnableBroadcastFilteringResponse,
    DisableBroadcastFilteringResponse,
    EnableGlobalMulticastFilteringResponse,
    DisableGlobalMulticastFilteringResponse,
)

_OPAQUE_STANDARD_BODY_NAMES = {
    PldmRequestOverNcsiOverRbtCommand: "PLDM Request over NC-SI over RBT",
    PldmRequestOverNcsiOverRbtResponse: "PLDM Request over NC-SI over RBT",
    QueryPendingNcPldmRequestResponse: "Query Pending NC PLDM Request",
    SendNcPldmReplyCommand: "Send NC PLDM Reply",
}

_OPAQUE_STANDARD_BODY_COMMAND_MODELS = (
    PldmRequestOverNcsiOverRbtCommand,
    SendNcPldmReplyCommand,
)

_OPAQUE_STANDARD_BODY_RESPONSE_MODELS = (
    PldmRequestOverNcsiOverRbtResponse,
    QueryPendingNcPldmRequestResponse,
)

_CONTROLLER_STATISTICS_FIELDS = (
    ("counter_cleared", "Counter Cleared"),
    ("rx_bytes", "RX Bytes"),
    ("tx_bytes", "TX Bytes"),
    ("rx_unicast_packets", "RX Unicast Packets"),
    ("rx_multicast_packets", "RX Multicast Packets"),
    ("rx_broadcast_packets", "RX Broadcast Packets"),
    ("tx_unicast_packets", "TX Unicast Packets"),
    ("tx_multicast_packets", "TX Multicast Packets"),
    ("tx_broadcast_packets", "TX Broadcast Packets"),
    ("fcs_errors", "FCS Errors"),
    ("alignment_errors", "Alignment Errors"),
    ("false_carrier_detections", "False Carrier Detections"),
    ("rx_runt_packets", "RX Runt Packets"),
    ("rx_jabber_packets", "RX Jabber Packets"),
    ("rx_pause_xon_frames", "RX Pause XON Frames"),
    ("rx_pause_xoff_frames", "RX Pause XOFF Frames"),
    ("tx_pause_xon_frames", "TX Pause XON Frames"),
    ("tx_pause_xoff_frames", "TX Pause XOFF Frames"),
    ("tx_single_collision_frames", "TX Single Collision Frames"),
    ("tx_multiple_collision_frames", "TX Multiple Collision Frames"),
    ("tx_late_collision_frames", "TX Late Collision Frames"),
    ("tx_excessive_collision_frames", "TX Excessive Collision Frames"),
    ("rx_control_frames", "RX Control Frames"),
    ("rx_64_byte_frames", "RX 64 Byte Frames"),
    ("rx_65_to_127_byte_frames", "RX 65 To 127 Byte Frames"),
    ("rx_128_to_255_byte_frames", "RX 128 To 255 Byte Frames"),
    ("rx_256_to_511_byte_frames", "RX 256 To 511 Byte Frames"),
    ("rx_512_to_1023_byte_frames", "RX 512 To 1023 Byte Frames"),
    ("rx_1024_to_1522_byte_frames", "RX 1024 To 1522 Byte Frames"),
    ("rx_1523_to_9022_byte_frames", "RX 1523 To 9022 Byte Frames"),
    ("tx_64_byte_frames", "TX 64 Byte Frames"),
    ("tx_65_to_127_byte_frames", "TX 65 To 127 Byte Frames"),
    ("tx_128_to_255_byte_frames", "TX 128 To 255 Byte Frames"),
    ("tx_256_to_511_byte_frames", "TX 256 To 511 Byte Frames"),
    ("tx_512_to_1023_byte_frames", "TX 512 To 1023 Byte Frames"),
    ("tx_1024_to_1522_byte_frames", "TX 1024 To 1522 Byte Frames"),
    ("tx_1523_to_9022_byte_frames", "TX 1523 To 9022 Byte Frames"),
    ("rx_valid_bytes", "RX Valid Bytes"),
    ("rx_error_runt_packets", "RX Error Runt Packets"),
    ("rx_error_jabber_packets", "RX Error Jabber Packets"),
)

_NCSI_STATISTICS_FIELDS = (
    ("rx_commands", "RX Commands"),
    ("dropped_commands", "Dropped Commands"),
    ("command_type_errors", "Command Type Errors"),
    ("command_checksum_errors", "Command Checksum Errors"),
    ("rx_packets", "RX Packets"),
    ("tx_packets", "TX Packets"),
    ("tx_aen_packets", "TX AEN Packets"),
)

_NCSI_PASS_THROUGH_STATISTICS_FIELDS = (
    ("tx_packets", "TX Packets"),
    ("tx_dropped_packets", "TX Dropped Packets"),
    ("tx_channel_errors", "TX Channel Errors"),
    ("tx_undersize_errors", "TX Undersize Errors"),
    ("rx_packets", "RX Packets"),
    ("rx_dropped_packets", "RX Dropped Packets"),
    ("rx_channel_errors", "RX Channel Errors"),
    ("rx_undersize_errors", "RX Undersize Errors"),
    ("rx_oversize_errors", "RX Oversize Errors"),
)
