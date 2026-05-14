from dataclasses import dataclass

from .errors import DecodeError, EncodeError, ValidationError

NCSI_ETHERTYPE = 0x88F8
VLAN_ETHERTYPE = 0x8100


@dataclass(frozen=True)
class EthernetFrameInfo:
    destination_mac: str
    source_mac: str
    vlan_id: int
    payload: bytes


def wrap_ethernet_frame(payload, *, destination_mac, source_mac, vlan_id=None):
    header = _parse_mac(destination_mac) + _parse_mac(source_mac)
    if vlan_id is None:
        return header + NCSI_ETHERTYPE.to_bytes(2, "big") + payload
    if not 0 <= vlan_id <= 0x0FFF:
        raise EncodeError("vlan_id must be in range 0..4095")
    return header + VLAN_ETHERTYPE.to_bytes(2, "big") + vlan_id.to_bytes(2, "big") + NCSI_ETHERTYPE.to_bytes(2, "big") + payload


def unwrap_ethernet_frame(frame):
    if len(frame) < 14:
        raise DecodeError("Ethernet Frame is too short")
    destination_mac = _format_mac(frame[0:6])
    source_mac = _format_mac(frame[6:12])
    ether_type = int.from_bytes(frame[12:14], "big")
    vlan_id = None
    payload_offset = 14
    if ether_type == VLAN_ETHERTYPE:
        if len(frame) < 18:
            raise DecodeError("VLAN Ethernet Frame is too short")
        vlan_id = int.from_bytes(frame[14:16], "big") & 0x0FFF
        ether_type = int.from_bytes(frame[16:18], "big")
        if ether_type == VLAN_ETHERTYPE:
            raise ValidationError("multi-tag Ethernet Frames are not supported")
        payload_offset = 18
    if ether_type != NCSI_ETHERTYPE:
        raise ValidationError("Ethernet Frame EtherType is not NC-SI")
    payload = _trim_ncsi_payload_padding(frame[payload_offset:])
    return EthernetFrameInfo(
        destination_mac=destination_mac,
        source_mac=source_mac,
        vlan_id=vlan_id,
        payload=payload,
    )


def _trim_ncsi_payload_padding(payload):
    if len(payload) < 20:
        raise DecodeError("NC-SI Payload in Ethernet Frame is too short")
    payload_length = int.from_bytes(payload[6:8], "big")
    total_length = 16 + ((payload_length + 3) & ~3) + 4
    if len(payload) < total_length:
        raise DecodeError("NC-SI Payload length exceeds Ethernet Frame data")
    return payload[:total_length]


def _parse_mac(value):
    parts = value.split(":")
    if len(parts) != 6:
        raise ValueError("MAC address must use six colon-separated bytes")
    return bytes(int(part, 16) for part in parts)


def _format_mac(value):
    return ":".join("%02x" % byte for byte in value)
