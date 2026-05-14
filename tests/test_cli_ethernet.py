import json
import subprocess
import sys
import unittest


VALID_GET_VERSION_ID = "0001002a152200000000000000000000ffffeab3"


class CliEthernetTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "ncsi_codec", *args],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def test_cli_wraps_payload_as_untagged_ethernet_frame(self):
        result = self.run_cli(
            "ethernet-wrap",
            "--hex",
            VALID_GET_VERSION_ID,
            "--destination-mac",
            "aa:bb:cc:dd:ee:ff",
            "--source-mac",
            "00:11:22:33:44:55",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "aabbccddeeff00112233445588f8" + VALID_GET_VERSION_ID,
        )

    def test_cli_wraps_payload_as_vlan_ethernet_frame(self):
        result = self.run_cli(
            "ethernet-wrap",
            "--hex",
            VALID_GET_VERSION_ID,
            "--destination-mac",
            "aa:bb:cc:dd:ee:ff",
            "--source-mac",
            "00:11:22:33:44:55",
            "--vlan-id",
            "291",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "aabbccddeeff0011223344558100012388f8" + VALID_GET_VERSION_ID,
        )

    def test_cli_unwraps_ethernet_frame_to_payload_hex(self):
        result = self.run_cli(
            "ethernet-unwrap",
            "--hex",
            "aabbccddeeff00112233445588f8" + VALID_GET_VERSION_ID,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), VALID_GET_VERSION_ID)

    def test_cli_unwraps_vlan_ethernet_frame_as_json_metadata(self):
        result = self.run_cli(
            "ethernet-unwrap",
            "--hex",
            "aabbccddeeff0011223344558100012388f8" + VALID_GET_VERSION_ID,
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["destination_mac"], "aa:bb:cc:dd:ee:ff")
        self.assertEqual(decoded["source_mac"], "00:11:22:33:44:55")
        self.assertEqual(decoded["vlan_id"], 291)
        self.assertEqual(decoded["payload_hex"], VALID_GET_VERSION_ID)

    def test_cli_unwraps_and_decodes_ethernet_frame_when_explicitly_requested(self):
        result = self.run_cli(
            "ethernet-unwrap",
            "--hex",
            "aabbccddeeff00112233445588f8" + VALID_GET_VERSION_ID,
            "--decode",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["ethernet"]["destination_mac"], "aa:bb:cc:dd:ee:ff")
        self.assertEqual(decoded["ethernet"]["source_mac"], "00:11:22:33:44:55")
        self.assertEqual(decoded["payload"]["kind"], "control_command")
        self.assertEqual(decoded["payload"]["name"], "Get Version ID")

    def test_cli_unwrap_reports_unsupported_multi_tag_frame_on_stderr(self):
        result = self.run_cli(
            "ethernet-unwrap",
            "--hex",
            "aabbccddeeff001122334455810000018100000288f8" + VALID_GET_VERSION_ID,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("multi-tag Ethernet Frames are not supported", result.stderr)


if __name__ == "__main__":
    unittest.main()
