import unittest

from ncsi_codec import DecodeError, ValidationError, decode_payload, unwrap_ethernet_frame, wrap_ethernet_frame


VALID_GET_VERSION_ID = bytes.fromhex("0001002a152200000000000000000000ffffeab3")


class EthernetHelpersTests(unittest.TestCase):
    def test_wrap_and_unwrap_untagged_ethernet_frame(self):
        frame = wrap_ethernet_frame(
            VALID_GET_VERSION_ID,
            destination_mac="aa:bb:cc:dd:ee:ff",
            source_mac="00:11:22:33:44:55",
        )

        self.assertEqual(
            frame.hex(),
            "aabbccddeeff00112233445588f8" + VALID_GET_VERSION_ID.hex(),
        )
        unwrapped = unwrap_ethernet_frame(frame)
        self.assertEqual(unwrapped.destination_mac, "aa:bb:cc:dd:ee:ff")
        self.assertEqual(unwrapped.source_mac, "00:11:22:33:44:55")
        self.assertIsNone(unwrapped.vlan_id)
        self.assertEqual(unwrapped.payload, VALID_GET_VERSION_ID)

    def test_wrap_and_unwrap_single_vlan_ethernet_frame(self):
        frame = wrap_ethernet_frame(
            VALID_GET_VERSION_ID,
            destination_mac="aa:bb:cc:dd:ee:ff",
            source_mac="00:11:22:33:44:55",
            vlan_id=291,
        )

        self.assertEqual(
            frame.hex(),
            "aabbccddeeff0011223344558100012388f8" + VALID_GET_VERSION_ID.hex(),
        )
        unwrapped = unwrap_ethernet_frame(frame)
        self.assertEqual(unwrapped.destination_mac, "aa:bb:cc:dd:ee:ff")
        self.assertEqual(unwrapped.source_mac, "00:11:22:33:44:55")
        self.assertEqual(unwrapped.vlan_id, 291)
        self.assertEqual(unwrapped.payload, VALID_GET_VERSION_ID)

    def test_unwrap_ignores_ethernet_padding_based_on_ncsi_payload_length(self):
        frame = wrap_ethernet_frame(
            VALID_GET_VERSION_ID,
            destination_mac="aa:bb:cc:dd:ee:ff",
            source_mac="00:11:22:33:44:55",
        ) + (b"\x00" * 26)

        unwrapped = unwrap_ethernet_frame(frame)

        self.assertEqual(unwrapped.payload, VALID_GET_VERSION_ID)

    def test_direct_payload_decode_still_rejects_padding_in_strict_mode(self):
        with self.assertRaises(ValidationError):
            decode_payload(VALID_GET_VERSION_ID + b"\x00")

    def test_unwrap_rejects_non_ncsi_ethertype(self):
        frame = bytes.fromhex("aabbccddeeff0011223344550800") + VALID_GET_VERSION_ID

        with self.assertRaisesRegex(ValidationError, "EtherType"):
            unwrap_ethernet_frame(frame)

    def test_unwrap_rejects_too_short_ethernet_frame(self):
        with self.assertRaisesRegex(DecodeError, "too short"):
            unwrap_ethernet_frame(b"\x00" * 13)

    def test_unwrap_rejects_multi_tag_ethernet_frame(self):
        frame = bytes.fromhex("aabbccddeeff001122334455810000018100000288f8") + VALID_GET_VERSION_ID

        with self.assertRaisesRegex(ValidationError, "multi-tag"):
            unwrap_ethernet_frame(frame)


if __name__ == "__main__":
    unittest.main()
