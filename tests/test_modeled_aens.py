import unittest

from ncsi_codec import ChannelId, InstanceId, PackageId, decode_payload, encode_payload
from ncsi_codec.models import (
    ConfigurationRequiredAen,
    HostDriverStatusFlags,
    HostNetworkControllerDriverStatusChangeAen,
    LinkStatusChangeAen,
    LinkStatusFlags,
)


class ModeledAenSetTests(unittest.TestCase):
    def test_link_status_change_aen_encodes_and_decodes(self):
        aen = LinkStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            link_status=LinkStatusFlags(raw=0x80000001),
            oem_link_status=0x11223344,
        )

        encoded = encode_payload(aen)

        self.assertEqual(encoded.hex(), "0001002aff22000c0000000000000000000000008000000111223344fffe3c40")
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, aen)
        self.assertEqual(decoded.payload.link_status.known_flags, ("link_up",))
        self.assertEqual(decoded.payload.link_status.unknown_mask, 0x80000000)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_configuration_required_aen_encodes_and_decodes(self):
        aen = ConfigurationRequiredAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
        )

        encoded = encode_payload(aen)

        self.assertEqual(encoded.hex(), "0001002aff220004000000000000000000000001ffff00ae")
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, aen)
        self.assertTrue(decoded.wire_checksum.valid)

    def test_host_network_controller_driver_status_change_aen_encodes_and_decodes(self):
        aen = HostNetworkControllerDriverStatusChangeAen(
            package_id=PackageId(1),
            channel_id=ChannelId(2),
            instance_id=InstanceId(42),
            host_driver_status=HostDriverStatusFlags(raw=0x80000001),
        )

        encoded = encode_payload(aen)

        self.assertEqual(encoded.hex(), "0001002aff22000800000000000000000000000280000001fffe80a8")
        decoded = decode_payload(encoded)
        self.assertEqual(decoded.payload, aen)
        self.assertEqual(decoded.payload.host_driver_status.known_flags, ("host_driver_ready",))
        self.assertEqual(decoded.payload.host_driver_status.unknown_mask, 0x80000000)
        self.assertTrue(decoded.wire_checksum.valid)


if __name__ == "__main__":
    unittest.main()
