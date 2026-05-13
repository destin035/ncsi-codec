import json
import subprocess
import sys
import unittest


class CliTracerTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "ncsi_codec", *args],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def test_cli_encodes_get_version_id_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-version-id",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a152200000000000000000000ffffeab3",
        )
        self.assertEqual(result.stderr, "")

    def test_cli_decodes_get_version_id_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffeab3",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Get Version ID")
        self.assertEqual(decoded["package_id"], 1)
        self.assertEqual(decoded["channel_id"], 2)
        self.assertEqual(decoded["instance_id"], 42)
        self.assertEqual(decoded["wire_checksum"]["hex"], "ffffeab3")
        self.assertTrue(decoded["wire_checksum"]["valid"])
        self.assertEqual(decoded["raw_hex"], "0001002a152200000000000000000000ffffeab3")

    def test_cli_decodes_get_version_id_command_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffeab3",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Command: Get Version ID", result.stdout)
        self.assertIn("Package ID: 1", result.stdout)
        self.assertIn("Channel ID: 2", result.stdout)
        self.assertIn("Instance ID: 42", result.stdout)
        self.assertIn("Wire Checksum: 0xffffeab3 (valid)", result.stdout)


if __name__ == "__main__":
    unittest.main()
